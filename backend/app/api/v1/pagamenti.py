"""
POST /api/v1/pagamento/avvia — crea ordine Nexi XPay MIT_RECURRING
POST /api/v1/webhook/nexi — gestione webhook Nexi (idempotente, HMAC)
GET  /api/v1/pagamento/{id}/ricevuta — download PDF ricevuta
GET  /api/v1/pagamenti/export — CSV/PDF filtrabili
"""
import csv
import hashlib
import hmac
import io
from datetime import datetime, date
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.deps import get_current_utente, require_operatore
from app.database import get_db
from app.models.pagamento import Pagamento, StatoPagamento
from app.models.polizza import Polizza
from app.models.robot import Robot
from app.models.user import Utente
from app.services import nexi, notifications, pdf_generator

router = APIRouter(prefix="", tags=["pagamenti"])


class AvviaPagamentoRequest(BaseModel):
    polizza_id: int
    importo_centesimi: int


class PagamentoOut(BaseModel):
    id: int
    polizza_id: int
    importo_centesimi: int
    nexi_payment_id: Optional[str]
    stato: str
    data_esecuzione: Optional[datetime]

    model_config = {"from_attributes": True}


class NexiWebhookPayload(BaseModel):
    paymentid: str
    orderid: str
    operation: str
    operationResult: str
    operationTime: str


@router.post("/pagamento/avvia", response_model=PagamentoOut, status_code=status.HTTP_201_CREATED)
async def avvia_pagamento(
    body: AvviaPagamentoRequest,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> Pagamento:
    result = await db.execute(select(Polizza).where(Polizza.id == body.polizza_id))
    polizza = result.scalar_one_or_none()
    if not polizza or not polizza.attiva:
        raise HTTPException(status_code=404, detail="Polizza non trovata o inattiva")

    nexi_resp = await nexi.create_recurring_order(
        polizza_id=body.polizza_id,
        importo_centesimi=body.importo_centesimi,
    )

    pagamento = Pagamento(
        polizza_id=body.polizza_id,
        importo_centesimi=body.importo_centesimi,
        nexi_payment_id=nexi_resp.get("paymentid"),
        stato=StatoPagamento.PENDING,
    )
    db.add(pagamento)
    await db.commit()
    await db.refresh(pagamento)
    return pagamento


@router.post("/webhook/nexi", status_code=status.HTTP_200_OK)
async def webhook_nexi(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> dict:
    body_bytes = await request.body()

    # HMAC-SHA256 signature verification
    signature = request.headers.get("X-Nexi-Mac", "")
    expected = hmac.new(
        settings.nexi_secret.encode() if hasattr(settings, "nexi_secret") else b"",
        body_bytes,
        hashlib.sha256,
    ).hexdigest()
    if settings.environment != "development" and not hmac.compare_digest(signature, expected):
        raise HTTPException(status_code=400, detail="Firma webhook non valida")

    import json
    data = json.loads(body_bytes)
    payment_id = data.get("paymentid")
    result_str = data.get("operationResult", "")

    result = await db.execute(
        select(Pagamento).where(Pagamento.nexi_payment_id == payment_id)
    )
    pagamento = result.scalar_one_or_none()
    if not pagamento:
        return {"status": "ignored", "reason": "payment not found"}

    # Idempotency: skip if already in final state
    if pagamento.stato in (StatoPagamento.AUTHORIZED, StatoPagamento.SETTLED):
        return {"status": "already_processed"}

    if result_str == "AUTHORIZED":
        pagamento.stato = StatoPagamento.AUTHORIZED
        pagamento.data_esecuzione = datetime.utcnow()
        await db.commit()
        await notifications.send_payment_confirmed(pagamento, db)
    elif result_str in ("FAILED", "DENIED", "CANCELLED"):
        pagamento.stato = StatoPagamento.FAILED
        pagamento.retry_count = pagamento.retry_count + 1
        await db.commit()
    else:
        pagamento.stato = StatoPagamento.SETTLED
        pagamento.data_esecuzione = datetime.utcnow()
        await db.commit()

    return {"status": "ok"}


@router.get("/pagamento/{pagamento_id}/ricevuta")
async def download_ricevuta(
    pagamento_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> StreamingResponse:
    result = await db.execute(select(Pagamento).where(Pagamento.id == pagamento_id))
    pagamento = result.scalar_one_or_none()
    if not pagamento:
        raise HTTPException(status_code=404, detail="Pagamento non trovato")
    if pagamento.stato not in (StatoPagamento.AUTHORIZED, StatoPagamento.SETTLED):
        raise HTTPException(status_code=400, detail="Ricevuta disponibile solo per pagamenti completati")

    pdf_bytes = await pdf_generator.generate_ricevuta_pdf(pagamento, db)
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=ricevuta_{pagamento_id}.pdf"},
    )


@router.get("/pagamenti/{pagamento_id}/ricevuta")
async def download_ricevuta_alias(
    pagamento_id: int,
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(get_current_utente),
) -> StreamingResponse:
    return await download_ricevuta(pagamento_id=pagamento_id, db=db, _=current)


@router.get("/polizze/{polizza_id}/pagamenti", response_model=list[PagamentoOut])
async def get_pagamenti_by_polizza(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> list[PagamentoOut]:
    q = await db.execute(
        select(Pagamento)
        .where(Pagamento.polizza_id == polizza_id)
        .order_by(Pagamento.id.desc())
    )
    return list(q.scalars().all())


@router.get("/pagamenti/export")
async def export_pagamenti(
    formato: str = Query("csv", regex="^(csv|pdf)$"),
    da: Optional[date] = Query(None),
    a: Optional[date] = Query(None),
    struttura_id: Optional[int] = Query(None),
    struttura_nome: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> StreamingResponse:
    q = select(Pagamento).join(Polizza).join(Robot)
    if da:
        q = q.where(Pagamento.data_esecuzione >= datetime.combine(da, datetime.min.time()))
    if a:
        q = q.where(Pagamento.data_esecuzione <= datetime.combine(a, datetime.max.time()))
    if struttura_id is not None:
        q = q.where(Robot.struttura_id == struttura_id)
    if struttura_nome:
        q = q.where(Robot.struttura_nome == struttura_nome)
    result = await db.execute(q)
    pagamenti = result.scalars().all()

    if formato == "csv":
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["id", "polizza_id", "importo_centesimi", "nexi_payment_id", "stato", "data"])
        for p in pagamenti:
            writer.writerow([
                p.id, p.polizza_id, p.importo_centesimi,
                p.nexi_payment_id, p.stato.value,
                p.data_esecuzione.isoformat() if p.data_esecuzione else "",
            ])
        content = buf.getvalue().encode()
        return StreamingResponse(
            io.BytesIO(content),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=pagamenti.csv"},
        )
    else:
        pdf_bytes = await pdf_generator.generate_pagamenti_pdf(pagamenti, db)
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=pagamenti.pdf"},
        )


@router.get("/pagamenti/report")
async def export_pagamenti_alias(
    formato: str = Query("csv", regex="^(csv|pdf)$"),
    da: Optional[date] = Query(None),
    a: Optional[date] = Query(None),
    struttura_id: Optional[int] = Query(None),
    struttura_nome: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(require_operatore),
) -> StreamingResponse:
    return await export_pagamenti(
        formato=formato,
        da=da,
        a=a,
        struttura_id=struttura_id,
        struttura_nome=struttura_nome,
        db=db,
        _=current,
    )
