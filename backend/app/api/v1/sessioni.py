"""
POST /api/v1/sessione/avvia  — apre sessione
POST /api/v1/sessione/chiudi — chiude sessione, calcola E_Wh e W
GET  /api/v1/sessioni/{id}/dati — dati grezzi aggregati per giunto
WebSocket /api/v1/sessione/{id}/stream — ingestion dati motori
"""
from __future__ import annotations

import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente
from app.database import get_db
from app.models.anomaly_log import AnomalyLog
from app.models.robot import Robot, RobotStato
from app.models.sessione import Sessione
from app.models.user import Utente
from app.services.algorithms import (
    JointSample,
    N_JOINTS,
    compute_energy_and_wear,
    validate_sample,
)

router = APIRouter(prefix="", tags=["sessioni"])


class AvviaRequest(BaseModel):
    robot_id: int


class ChiudiResponse(BaseModel):
    sessione_id: int
    energia_wh: float
    W_cumulativo: float
    durata_secondi: float
    anomalie_scartate: int


class SessioneOut(BaseModel):
    id: int
    robot_id: int
    utente_id: int
    ts_inizio: datetime
    ts_fine: datetime | None
    energia_wh: float | None
    W_cumulativo: float | None

    model_config = {"from_attributes": True}


class PaginatedSessioniOut(BaseModel):
    items: list[SessioneOut]
    total: int
    page: int
    size: int


# In-memory buffer per accumulare campioni durante la sessione
# {sessione_id: {"samples": [[JointSample, ...], ...], "anomaly_count": int}}
_session_buffers: dict[int, dict[str, Any]] = {}


@router.post("/sessione/avvia", response_model=SessioneOut, status_code=201)
async def avvia_sessione(
    body: AvviaRequest,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> Sessione:
    result = await db.execute(select(Robot).where(Robot.id == body.robot_id))
    robot = result.scalar_one_or_none()
    if not robot:
        raise HTTPException(status_code=404, detail="Robot non trovato")
    if robot.stato not in (RobotStato.DISPONIBILE, RobotStato.IN_USO):
        raise HTTPException(status_code=409, detail=f"Robot in stato {robot.stato}, non avviabile")

    sessione = Sessione(
        robot_id=body.robot_id,
        utente_id=utente.id,
        ts_inizio=datetime.now(timezone.utc),
    )
    db.add(sessione)
    await db.commit()
    await db.refresh(sessione)
    _session_buffers[sessione.id] = {"samples": [], "anomaly_count": 0}
    return sessione


@router.post("/sessione/chiudi", response_model=ChiudiResponse)
async def chiudi_sessione(
    sessione_id: int,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> ChiudiResponse:
    result = await db.execute(select(Sessione).where(Sessione.id == sessione_id))
    sessione = result.scalar_one_or_none()
    if not sessione:
        raise HTTPException(status_code=404, detail="Sessione non trovata")
    if sessione.utente_id != utente.id:
        raise HTTPException(status_code=403, detail="Sessione non di proprietà")
    if sessione.ts_fine:
        raise HTTPException(status_code=409, detail="Sessione già chiusa")

    buf = _session_buffers.pop(sessione.id, {"samples": [], "anomaly_count": 0})
    samples = buf["samples"]
    anomaly_count = buf["anomaly_count"]

    E_Wh, W = compute_energy_and_wear(samples) if samples else (0.0, 0.0)
    now = datetime.now(timezone.utc)
    durata = (now - sessione.ts_inizio).total_seconds()

    sessione.ts_fine = now
    sessione.energia_wh = E_Wh
    sessione.W_cumulativo = W

    # Update robot cumulative wear
    result_r = await db.execute(select(Robot).where(Robot.id == sessione.robot_id))
    robot = result_r.scalar_one_or_none()

    await db.commit()
    return ChiudiResponse(
        sessione_id=sessione.id,
        energia_wh=E_Wh,
        W_cumulativo=W,
        durata_secondi=durata,
        anomalie_scartate=anomaly_count,
    )


@router.get("/sessioni", response_model=PaginatedSessioniOut)
async def list_sessioni(
    paziente_id: int | None = None,
    page: int = 1,
    size: int = 20,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> PaginatedSessioniOut:
    target_id = utente.id if paziente_id in (None, 0) else paziente_id
    if target_id != utente.id and utente.ruolo.value != "operatore":
        raise HTTPException(status_code=403, detail="Accesso non autorizzato")

    base_q = select(Sessione).where(Sessione.utente_id == target_id).order_by(Sessione.ts_inizio.desc())
    total_q = await db.execute(select(func.count()).select_from(Sessione).where(Sessione.utente_id == target_id))
    total = int(total_q.scalar_one() or 0)
    q = await db.execute(base_q.offset((page - 1) * size).limit(size))
    items = list(q.scalars().all())
    return PaginatedSessioniOut(
        items=items,
        total=total,
        page=page,
        size=size,
    )


@router.get("/sessioni/{sessione_id}/dati")
async def get_dati_sessione(
    sessione_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> dict:
    result = await db.execute(select(Sessione).where(Sessione.id == sessione_id))
    sessione = result.scalar_one_or_none()
    if not sessione:
        raise HTTPException(status_code=404, detail="Sessione non trovata")
    # Return aggregated per-joint data stored in DB
    return {
        "sessione_id": sessione.id,
        "ts_inizio": sessione.ts_inizio.isoformat(),
        "ts_fine": sessione.ts_fine.isoformat() if sessione.ts_fine else None,
        "energia_wh": sessione.energia_wh,
        "W_cumulativo": sessione.W_cumulativo,
    }


@router.websocket("/sessione/{sessione_id}/stream")
async def sessione_stream(
    websocket: WebSocket,
    sessione_id: int,
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    WebSocket endpoint for real-time motor data ingestion at 20 Hz.

    Client sends JSON frames: {"joints": [{"tau": f, "omega": f, "temp": f}, ...x12]}
    Server validates each sample, buffers valid ones, logs anomalies.
    """
    await websocket.accept()

    result = await db.execute(select(Sessione).where(Sessione.id == sessione_id))
    sessione = result.scalar_one_or_none()
    if not sessione or sessione.ts_fine:
        await websocket.close(code=4004)
        return

    if sessione_id not in _session_buffers:
        _session_buffers[sessione_id] = {"samples": [], "anomaly_count": 0}
    buf = _session_buffers[sessione_id]

    try:
        while True:
            raw = await websocket.receive_text()
            data = json.loads(raw)
            joints_raw = data.get("joints", [])
            if len(joints_raw) != N_JOINTS:
                await websocket.send_json({"error": f"Expected {N_JOINTS} joints"})
                continue

            frame: list[JointSample] = []
            ts = datetime.now(timezone.utc)
            for i, j in enumerate(joints_raw):
                sample = JointSample(tau=j["tau"], omega=j["omega"], temp=j["temp"])
                anomaly = validate_sample(sample)
                if anomaly:
                    log = AnomalyLog(
                        sessione_id=sessione_id,
                        timestamp=ts,
                        giunto_index=i,
                        valore_coppia=sample.tau,
                        valore_temperatura=sample.temp,
                        motivo=anomaly,
                    )
                    db.add(log)
                    buf["anomaly_count"] += 1
                else:
                    frame.append(sample)

            if frame:
                buf["samples"].append(frame)

            await db.flush()
            await websocket.send_json({"ok": True, "frame_joints": len(frame)})

    except WebSocketDisconnect:
        await db.commit()
    except Exception as exc:
        await websocket.close(code=1011)
        await db.rollback()
        raise exc


# In-memory magic link store {token: {"sessione_id": int, "expires": datetime}}
_magic_links: dict[str, dict] = {}


@router.post("/sessioni/{sessione_id}/magic-link")
async def create_magic_link(
    sessione_id: int,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> dict:
    """Generate a 7-day magic link for sharing the session PDF (T4.1.3.1 #53)."""
    result = await db.execute(select(Sessione).where(Sessione.id == sessione_id))
    sessione = result.scalar_one_or_none()
    if not sessione or sessione.utente_id != utente.id:
        raise HTTPException(status_code=404, detail="Sessione non trovata")

    token = secrets.token_urlsafe(32)
    _magic_links[token] = {
        "sessione_id": sessione_id,
        "expires": datetime.now(timezone.utc) + timedelta(days=7),
    }
    return {"token": token, "expires_in_days": 7}


@router.get("/sessioni/magic/{token}/pdf")
async def download_via_magic_link(
    token: str,
    db: AsyncSession = Depends(get_db),
) -> Any:
    """Download session PDF via magic link (no auth required)."""
    from fastapi.responses import StreamingResponse
    import io

    link = _magic_links.get(token)
    if not link or datetime.now(timezone.utc) > link["expires"]:
        raise HTTPException(status_code=410, detail="Link scaduto o non valido")

    result = await db.execute(select(Sessione).where(Sessione.id == link["sessione_id"]))
    sessione = result.scalar_one_or_none()
    if not sessione:
        raise HTTPException(status_code=404, detail="Sessione non trovata")

    from app.services.pdf_generator import generate_sessione_pdf
    pdf_bytes = await generate_sessione_pdf(sessione, db)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=sessione_{sessione.id}.pdf"},
    )
