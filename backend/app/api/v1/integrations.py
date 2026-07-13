"""
Epic 5 — Integrazione sistema esterno (Vector DB / LLM agent).

T5.1.1.2 #37: dual-write DB + replication log staging Redis
T5.1.2.1 #47: health check + conteggio messaggi coda
T5.1.3.1 #38: JSON validator schema messaggi outbound
T5.1.3.2 #60: tracciamento errori validazione con flag INVALID
T5.2.1.1 #61: worker asincrono outbound → webhook agente esterno
T5.2.2.1 #62: proxy endpoint LLM Q/A paziente
T5.2.3.1 #63: tabella EntryLog audit inbound/outbound
"""
from __future__ import annotations

import csv
import io
import json
import time
from datetime import datetime, timezone
from typing import Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.deps import get_current_utente, require_operatore
from app.database import get_db
from app.integrations.redis_streams import get_redis_client
from app.models.entry_log import EntryLog, DirectionEnum, EsitoEnum
from app.models.user import Utente

router = APIRouter(prefix="/integrations", tags=["integrations"])


# --- JSON Schema Validator for outbound payloads ---

class OutboundPayload(BaseModel):
    userId: int
    sessionId: int
    timestamp: str
    data: dict

    @field_validator("timestamp")
    @classmethod
    def ts_is_iso(cls, v: str) -> str:
        try:
            datetime.fromisoformat(v)
        except ValueError:
            raise ValueError("timestamp must be ISO-8601")
        return v


async def _log_entry(
    db: AsyncSession,
    direzione: DirectionEnum,
    tipo: str,
    esito: EsitoEnum,
    payload_preview: str | None = None,
    errore: str | None = None,
    utente_id: int | None = None,
    sessione_id: int | None = None,
) -> None:
    log = EntryLog(
        timestamp=datetime.now(timezone.utc),
        direzione=direzione,
        tipo=tipo,
        esito=esito,
        payload_preview=payload_preview,
        errore=errore,
        utente_id=utente_id,
        sessione_id=sessione_id,
    )
    db.add(log)
    await db.commit()


# --- Dual-write: persist to DB + publish to Redis Stream ---

async def dual_write_sessione_event(
    sessione_id: int,
    utente_id: int,
    db: AsyncSession,
    extra: dict | None = None,
) -> None:
    """
    Write session data to Redis Streams (outbound to external agent).
    Called by the sessione chiudi controller after saving to DB.
    """
    payload = OutboundPayload(
        userId=utente_id,
        sessionId=sessione_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        data=extra or {},
    )
    payload_json = payload.model_dump_json()

    client = await get_redis_client()
    try:
        await client.xadd(settings.redis_stream_outbound, {"payload": payload_json})
        await _log_entry(
            db,
            DirectionEnum.OUTBOUND,
            "SESSION_CLOSED",
            EsitoEnum.OK,
            payload_preview=payload_json[:500],
            utente_id=utente_id,
            sessione_id=sessione_id,
        )
    except Exception as exc:
        await _log_entry(
            db,
            DirectionEnum.OUTBOUND,
            "SESSION_CLOSED",
            EsitoEnum.FAILED,
            errore=str(exc),
            utente_id=utente_id,
            sessione_id=sessione_id,
        )
    finally:
        await client.aclose()


# --- Health check + queue metrics ---

class QueueHealthOut(BaseModel):
    outbound_pending: int
    inbound_pending: int
    status: str
    alert: bool


class SistemaHealthOut(BaseModel):
    redis_ok: bool
    latenza_ms: int
    messaggi_in_coda: int
    allarme_coda: bool


@router.get("/health", response_model=QueueHealthOut)
async def queue_health(_: Utente = Depends(get_current_utente)) -> QueueHealthOut:
    client = await get_redis_client()
    try:
        outbound_len = await client.xlen(settings.redis_stream_outbound)
        inbound_len = await client.xlen(settings.redis_stream_inbound)
    finally:
        await client.aclose()

    alert = outbound_len > 100 or inbound_len > 100
    return QueueHealthOut(
        outbound_pending=outbound_len,
        inbound_pending=inbound_len,
        status="degraded" if alert else "ok",
        alert=alert,
    )


@router.get("/sistema/health", response_model=SistemaHealthOut)
async def sistema_health(_: Utente = Depends(get_current_utente)) -> SistemaHealthOut:
    t0 = time.monotonic()
    client = await get_redis_client()
    try:
        redis_ok = await client.ping()
        outbound_len = await client.xlen(settings.redis_stream_outbound)
        inbound_len = await client.xlen(settings.redis_stream_inbound)
    except Exception:
        redis_ok = False
        outbound_len = 0
        inbound_len = 0
    finally:
        await client.aclose()

    latenza_ms = round((time.monotonic() - t0) * 1000)
    messaggi_in_coda = outbound_len + inbound_len
    return SistemaHealthOut(
        redis_ok=bool(redis_ok),
        latenza_ms=latenza_ms,
        messaggi_in_coda=messaggi_in_coda,
        allarme_coda=messaggi_in_coda > 100,
    )


# --- Validate outbound payload schema ---

class ValidatePayloadResponse(BaseModel):
    valid: bool
    errors: list[str]


@router.post("/validate-payload", response_model=ValidatePayloadResponse)
async def validate_payload(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> ValidatePayloadResponse:
    errors: list[str] = []
    try:
        OutboundPayload(**payload)
    except Exception as exc:
        errors = [str(e) for e in exc.errors()] if hasattr(exc, "errors") else [str(exc)]
        await _log_entry(
            db,
            DirectionEnum.OUTBOUND,
            "VALIDATE",
            EsitoEnum.INVALID,
            payload_preview=json.dumps(payload)[:500],
            errore="; ".join(errors),
        )
    return ValidatePayloadResponse(valid=not errors, errors=errors)


# --- LLM proxy (Patient Diary Q/A) ---

class LLMQueryRequest(BaseModel):
    question: str
    sessione_id: Optional[int] = None


class LLMQueryResponse(BaseModel):
    answer: str
    sources: list[str]
    latency_ms: float


class ConsiglioLLMRequest(BaseModel):
    domanda: str


class ConsiglioLLMSource(BaseModel):
    titolo: str
    url: str


class ConsiglioLLMResponse(BaseModel):
    risposta: str
    fonti: list[ConsiglioLLMSource]
    ts: str


@router.post("/llm/query", response_model=LLMQueryResponse)
async def llm_proxy(
    body: LLMQueryRequest,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> LLMQueryResponse:
    t0 = time.monotonic()
    if not settings.external_agent_webhook_url:
        # Stub response for development
        answer = f"[STUB] Risposta alla domanda: '{body.question}'"
        await _log_entry(
            db, DirectionEnum.INBOUND, "LLM_QUERY", EsitoEnum.OK,
            payload_preview=body.question[:200], utente_id=utente.id,
        )
        return LLMQueryResponse(
            answer=answer,
            sources=["stub"],
            latency_ms=round((time.monotonic() - t0) * 1000, 1),
        )

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{settings.external_agent_webhook_url}/query",
                json={"question": body.question, "userId": utente.id, "sessionId": body.sessione_id},
                headers={"X-Api-Key": settings.external_agent_api_key},
            )
            resp.raise_for_status()
            data = resp.json()

        await _log_entry(
            db, DirectionEnum.INBOUND, "LLM_QUERY", EsitoEnum.OK,
            payload_preview=body.question[:200], utente_id=utente.id, sessione_id=body.sessione_id,
        )
        return LLMQueryResponse(
            answer=data.get("answer", ""),
            sources=data.get("sources", []),
            latency_ms=round((time.monotonic() - t0) * 1000, 1),
        )
    except Exception as exc:
        await _log_entry(
            db, DirectionEnum.INBOUND, "LLM_QUERY", EsitoEnum.FAILED,
            errore=str(exc), utente_id=utente.id,
        )
        raise HTTPException(status_code=502, detail=f"LLM agent non raggiungibile: {exc}")


@router.post("/llm/chiedi", response_model=ConsiglioLLMResponse)
async def llm_proxy_alias(
    body: ConsiglioLLMRequest,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> ConsiglioLLMResponse:
    result = await llm_proxy(LLMQueryRequest(question=body.domanda), db=db, utente=utente)
    return ConsiglioLLMResponse(
        risposta=result.answer,
        fonti=[ConsiglioLLMSource(titolo=s, url=s) for s in result.sources],
        ts=datetime.now(timezone.utc).isoformat(),
    )


# --- Audit log endpoint for DPO ---

class EntryLogOut(BaseModel):
    id: int
    timestamp: datetime
    direzione: str
    tipo: str
    esito: str
    utente_id: Optional[int]
    sessione_id: Optional[int]
    errore: Optional[str]

    model_config = {"from_attributes": True}


@router.get("/audit-log", response_model=list[EntryLogOut])
async def audit_log(
    direzione: Optional[str] = Query(None),
    esito: Optional[str] = Query(None),
    limit: int = Query(100, le=1000),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[EntryLog]:
    q = select(EntryLog).order_by(EntryLog.timestamp.desc()).limit(limit)
    if direzione:
        q = q.where(EntryLog.direzione == direzione)
    if esito:
        q = q.where(EntryLog.esito == esito)
    result = await db.execute(q)
    return list(result.scalars().all())


@router.get("/sistema/audit", response_model=list[EntryLogOut])
async def audit_log_alias(
    direzione: Optional[str] = Query(None),
    esito: Optional[str] = Query(None),
    limit: int = Query(100, le=1000),
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(require_operatore),
) -> list[EntryLog]:
    return await audit_log(direzione=direzione, esito=esito, limit=limit, db=db, _=current)


@router.get("/sistema/audit/export")
async def audit_export_alias(
    direzione: Optional[str] = Query(None),
    esito: Optional[str] = Query(None),
    limit: int = Query(100, le=1000),
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(require_operatore),
) -> StreamingResponse:
    rows = await audit_log(direzione=direzione, esito=esito, limit=limit, db=db, _=current)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "timestamp", "direzione", "tipo", "esito", "utente_id", "sessione_id", "errore"])
    for r in rows:
        writer.writerow([
            r.id,
            r.timestamp.isoformat(),
            r.direzione,
            r.tipo,
            r.esito,
            r.utente_id if r.utente_id is not None else "",
            r.sessione_id if r.sessione_id is not None else "",
            r.errore or "",
        ])
    return StreamingResponse(
        io.BytesIO(buf.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=audit-log.csv"},
    )
