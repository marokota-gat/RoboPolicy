"""
POST /api/v1/polizze/crea — crea polizza (T2.1.1.3 #20)
GET  /api/v1/polizza/{id} — dettaglio con sconto corrente
GET  /api/v1/polizza/{id}/storico-usura — storico W per sessione (T1.2.2.1 #26)
GET  /api/v1/polizza/{id}/comparazione-usura — comparazione per struttura (T3.2.2.1 #34)
"""
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente, require_operatore
from app.database import get_db
from app.models.polizza import Polizza, TipologiaPolizza
from app.services.algorithms import compute_sconto_totale, compute_importo_finale
from app.models.polizza_history import PolizzaHistory
from app.models.robot import Robot
from app.models.sconto_history import ScontoHistory
from app.models.sessione import Sessione
from app.models.user import Utente

router = APIRouter(prefix="/polizze", tags=["polizze"])


class CreaPolizzaRequest(BaseModel):
    utente_id: int
    robot_id: int
    tipologia: TipologiaPolizza
    canone_base: int
    data_inizio: date
    data_scadenza: Optional[date] = None


class PolizzaOut(BaseModel):
    id: int
    utente_id: int
    robot_id: int
    tipologia: str
    canone_base: int
    sconto_percentuale: float
    data_inizio: date
    data_scadenza: Optional[date]
    attiva: bool

    model_config = {"from_attributes": True}


class StoricoPuntoUsura(BaseModel):
    sessione_id: int
    data: str
    W: float


class ModificaPolizzaRequest(BaseModel):
    """Schema che il Frontend manda: campi opzionali + motivazione obbligatoria."""
    tipologia: Optional[TipologiaPolizza] = None
    canone_base: Optional[int] = None
    data_scadenza: Optional[date] = None
    # "stato" è l'alias FE per il flag booleano attiva/sospesa
    stato: Optional[str] = None
    motivazione: str


class CanonePreviewRequest(BaseModel):
    canone_base: int
    sconto_tok: float
    sconto_man: float


class CanonePreviewResponse(BaseModel):
    canone_base: int
    sconto_tok: float
    sconto_man: float
    sconto_tot: float
    importo_finale: int


@router.post("/preview-canone", response_model=CanonePreviewResponse)
async def preview_canone(
    body: CanonePreviewRequest,
) -> CanonePreviewResponse:
    """Calcola il canone finale applicando gli sconti senza persistere nulla (BB-04)."""
    sconto_tot = compute_sconto_totale(body.sconto_tok, body.sconto_man)
    importo_finale = compute_importo_finale(body.canone_base, sconto_tot)
    return CanonePreviewResponse(
        canone_base=body.canone_base,
        sconto_tok=round(body.sconto_tok, 6),
        sconto_man=round(body.sconto_man, 6),
        sconto_tot=round(sconto_tot, 6),
        importo_finale=importo_finale,
    )


class PaginatedPolizzeOut(BaseModel):
    items: list[PolizzaOut]
    total: int
    page: int
    size: int


@router.get("", response_model=PaginatedPolizzeOut)
async def list_polizze(
    page: int = 1,
    size: int = 20,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(require_operatore),
) -> PaginatedPolizzeOut:
    total = (await db.execute(select(func.count(Polizza.id)))).scalar_one()
    result = await db.execute(
        select(Polizza).order_by(Polizza.id.desc()).offset((page - 1) * size).limit(size)
    )
    items = [PolizzaOut.model_validate(p) for p in result.scalars().all()]
    return PaginatedPolizzeOut(items=items, total=total, page=page, size=size)


@router.post("/crea", response_model=PolizzaOut, status_code=status.HTTP_201_CREATED)
async def crea_polizza(
    body: CreaPolizzaRequest,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(require_operatore),
) -> Polizza:
    robot_q = await db.execute(select(Robot).where(Robot.id == body.robot_id))
    if not robot_q.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Robot non trovato")

    polizza = Polizza(
        utente_id=body.utente_id,
        robot_id=body.robot_id,
        tipologia=body.tipologia,
        canone_base=body.canone_base,
        data_inizio=body.data_inizio,
        data_scadenza=body.data_scadenza,
    )
    db.add(polizza)
    await db.commit()
    await db.refresh(polizza)
    return polizza


@router.get("/{polizza_id}", response_model=PolizzaOut)
async def get_polizza(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> Polizza:
    result = await db.execute(select(Polizza).where(Polizza.id == polizza_id))
    polizza = result.scalar_one_or_none()
    if not polizza:
        raise HTTPException(status_code=404, detail="Polizza non trovata")
    return polizza


@router.get("/polizza/{polizza_id}", response_model=PolizzaOut)
async def get_polizza_alias(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(get_current_utente),
) -> Polizza:
    return await get_polizza(polizza_id=polizza_id, db=db, _=current)


@router.patch("/{polizza_id}", response_model=PolizzaOut)
async def modifica_polizza(
    polizza_id: int,
    body: ModificaPolizzaRequest,
    db: AsyncSession = Depends(get_db),
    autore: Utente = Depends(require_operatore),
) -> Polizza:
    result = await db.execute(select(Polizza).where(Polizza.id == polizza_id))
    polizza = result.scalar_one_or_none()
    if not polizza:
        raise HTTPException(status_code=404, detail="Polizza non trovata")

    # Costruiamo la mappa {campo_db: nuovo_valore} dai campi non-None del body
    # "stato" è il nome FE che mappa su attiva (bool)
    aggiornamenti: dict[str, object] = {}
    if body.tipologia is not None:
        aggiornamenti["tipologia"] = body.tipologia
    if body.canone_base is not None:
        aggiornamenti["canone_base"] = body.canone_base
    if body.data_scadenza is not None:
        aggiornamenti["data_scadenza"] = body.data_scadenza
    if body.stato is not None:
        # "attiva" → attiva=True, qualunque altro valore → attiva=False
        aggiornamenti["attiva"] = body.stato == "attiva"

    if not aggiornamenti:
        raise HTTPException(status_code=400, detail="Nessun campo da modificare")

    for campo, nuovo_val in aggiornamenti.items():
        valore_prec = str(getattr(polizza, campo))
        setattr(polizza, campo, nuovo_val)
        history = PolizzaHistory(
            polizza_id=polizza_id,
            autore_id=autore.id,
            campo_modificato=campo,
            valore_precedente=valore_prec,
            valore_nuovo=str(nuovo_val),
            motivo=body.motivazione,
        )
        db.add(history)

    await db.commit()
    await db.refresh(polizza)
    return polizza


@router.delete("/{polizza_id}", status_code=status.HTTP_204_NO_CONTENT)
async def elimina_polizza(
    polizza_id: int,
    hard: bool = Query(False, description="Se true, eliminazione fisica (irreversibile)"),
    db: AsyncSession = Depends(get_db),
    autore: Utente = Depends(require_operatore),
) -> None:
    result = await db.execute(select(Polizza).where(Polizza.id == polizza_id))
    polizza = result.scalar_one_or_none()
    if not polizza:
        raise HTTPException(status_code=404, detail="Polizza non trovata")

    if hard:
        # Elimina prima le righe di storico che referenziano la polizza (FK NOT NULL)
        await db.execute(delete(PolizzaHistory).where(PolizzaHistory.polizza_id == polizza_id))
        await db.execute(delete(ScontoHistory).where(ScontoHistory.polizza_id == polizza_id))
        await db.delete(polizza)
        await db.commit()
        return

    # Soft delete: imposta attiva=False e registra in storico
    valore_prec = str(polizza.attiva)
    polizza.attiva = False
    history = PolizzaHistory(
        polizza_id=polizza_id,
        autore_id=autore.id,
        campo_modificato="attiva",
        valore_precedente=valore_prec,
        valore_nuovo="False",
        motivo="Soft delete richiesto dall'operatore",
    )
    db.add(history)
    await db.commit()


@router.get("/{polizza_id}/storico-usura", response_model=list[StoricoPuntoUsura])
async def storico_usura(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> list[dict]:
    result = await db.execute(select(Polizza).where(Polizza.id == polizza_id))
    polizza = result.scalar_one_or_none()
    if not polizza:
        raise HTTPException(status_code=404, detail="Polizza non trovata")

    q = await db.execute(
        select(Sessione)
        .where(Sessione.robot_id == polizza.robot_id)
        .where(Sessione.W_cumulativo.is_not(None))
        .order_by(Sessione.ts_inizio)
    )
    sessioni = q.scalars().all()
    return [
        {
            "sessione_id": s.id,
            "data": s.ts_inizio.date().isoformat(),
            "W": s.W_cumulativo,
        }
        for s in sessioni
    ]


@router.get("/{polizza_id}/storico", response_model=list[StoricoPuntoUsura])
async def storico_usura_alias(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(get_current_utente),
) -> list[dict]:
    return await storico_usura(polizza_id=polizza_id, db=db, _=current)


@router.get("/{polizza_id}/storico-sconti")
async def storico_sconti(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> list[dict]:
    result = await db.execute(select(Polizza).where(Polizza.id == polizza_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Polizza non trovata")

    q = await db.execute(
        select(ScontoHistory)
        .where(ScontoHistory.polizza_id == polizza_id)
        .order_by(ScontoHistory.created_at.desc())
    )
    return [
        {
            "id": h.id,
            "causa": h.causa,
            "sconto_precedente": h.sconto_precedente,
            "sconto_nuovo": h.sconto_nuovo,
            "dettaglio": h.dettaglio,
            "created_at": h.created_at.isoformat(),
        }
        for h in q.scalars().all()
    ]


@router.get("/{polizza_id}/sconti")
async def storico_sconti_alias(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(get_current_utente),
) -> list[dict]:
    return await storico_sconti(polizza_id=polizza_id, db=db, _=current)
