"""
Manutenzioni straordinarie: checks, state transitions, tecnico reset.
- T1.2.3.1 #27: check 80% → pre-manutenzione event
- T1.3.1.1 #29: check 100% → apertura manutenzione
- T1.3.2.2 #42: PENDING→FATTURATO/ANNULLATO transition
- T1.3.3.2 #43: salva intervento tecnico + reset W=0
"""
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente, require_operatore
from app.database import get_db
from app.models.manutenzione import Manutenzione, StatoManutenzione
from app.models.robot import Robot, RobotStato
from app.models.sessione import Sessione
from app.models.user import Utente
from app.services import notifications

router = APIRouter(prefix="/manutenzioni", tags=["manutenzioni"])

W_PRE_MAINT_THRESHOLD = 0.80
W_MAINT_THRESHOLD = 1.00


class ManutenzioneOut(BaseModel):
    id: int
    sessione_id: int
    robot_id: int
    indice_usura_rilevato: float
    importo: Optional[int]
    stato: str
    note_tecnico: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class TransizioneRequest(BaseModel):
    nuovo_stato: StatoManutenzione
    importo: Optional[int] = None
    note: Optional[str] = None


class InterventoRequest(BaseModel):
    tipo: str
    tecnico_nome: str
    note: Optional[str] = None


async def check_soglie_dopo_sessione(sessione: Sessione, db: AsyncSession) -> dict:
    """
    Called after closing a sessione. Checks 80% and 100% W thresholds.
    Returns dict with flags: pre_manutenzione, manutenzione_aperta.
    """
    robot_q = await db.execute(select(Robot).where(Robot.id == sessione.robot_id))
    robot = robot_q.scalar_one_or_none()
    if not robot or not sessione.W_cumulativo:
        return {}

    W = sessione.W_cumulativo
    W_soglia = robot.W_soglia
    ratio = W / W_soglia
    result = {}

    if ratio >= W_MAINT_THRESHOLD:
        existing = await db.execute(
            select(Manutenzione)
            .where(Manutenzione.robot_id == robot.id)
            .where(Manutenzione.stato == StatoManutenzione.PENDING)
        )
        if not existing.scalar_one_or_none():
            manutenzione = Manutenzione(
                sessione_id=sessione.id,
                robot_id=robot.id,
                indice_usura_rilevato=W,
                stato=StatoManutenzione.PENDING,
            )
            robot.stato = RobotStato.MANUTENZIONE
            db.add(manutenzione)
            await db.commit()
            result["manutenzione_aperta"] = True
            result["manutenzione_id"] = manutenzione.id

    elif ratio >= W_PRE_MAINT_THRESHOLD:
        result["pre_manutenzione"] = True
        result["W_percentuale"] = round(ratio * 100, 1)

    return result


@router.get("", response_model=list[ManutenzioneOut])
async def list_manutenzioni(
    robot_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[Manutenzione]:
    q = select(Manutenzione)
    if robot_id:
        q = q.where(Manutenzione.robot_id == robot_id)
    result = await db.execute(q.order_by(Manutenzione.created_at.desc()))
    return list(result.scalars().all())


@router.patch("/{manutenzione_id}/stato", response_model=ManutenzioneOut)
async def transizione_stato(
    manutenzione_id: int,
    body: TransizioneRequest,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> Manutenzione:
    result = await db.execute(select(Manutenzione).where(Manutenzione.id == manutenzione_id))
    man = result.scalar_one_or_none()
    if not man:
        raise HTTPException(status_code=404, detail="Manutenzione non trovata")
    if man.stato != StatoManutenzione.PENDING:
        raise HTTPException(status_code=409, detail="Solo le manutenzioni PENDING possono essere aggiornate")

    man.stato = body.nuovo_stato
    if body.importo is not None:
        man.importo = body.importo
    if body.note:
        man.note_tecnico = body.note

    if body.nuovo_stato == StatoManutenzione.ANNULLATO:
        robot_q = await db.execute(select(Robot).where(Robot.id == man.robot_id))
        robot = robot_q.scalar_one_or_none()
        if robot:
            robot.stato = RobotStato.DISPONIBILE

    await db.commit()
    await db.refresh(man)
    return man


@router.post("/{manutenzione_id}/intervento", response_model=ManutenzioneOut)
async def salva_intervento(
    manutenzione_id: int,
    body: InterventoRequest,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> Manutenzione:
    result = await db.execute(select(Manutenzione).where(Manutenzione.id == manutenzione_id))
    man = result.scalar_one_or_none()
    if not man:
        raise HTTPException(status_code=404, detail="Manutenzione non trovata")

    man.tecnico_nome = body.tecnico_nome
    man.note_tecnico = f"[{body.tipo}] {body.note or ''}"
    man.data_intervento = datetime.now(timezone.utc)
    man.stato = StatoManutenzione.FATTURATO

    # Reset robot W=0 and restore to DISPONIBILE
    robot_q = await db.execute(select(Robot).where(Robot.id == man.robot_id))
    robot = robot_q.scalar_one_or_none()
    if robot:
        robot.stato = RobotStato.DISPONIBILE

    # Reset W on all open sessioni for this robot (W_soglia reset semantics)
    sess_q = await db.execute(
        select(Sessione)
        .where(Sessione.robot_id == man.robot_id)
        .where(Sessione.ts_fine.is_not(None))
        .order_by(Sessione.ts_inizio.desc())
        .limit(1)
    )
    last_sess = sess_q.scalar_one_or_none()
    if last_sess:
        last_sess.W_cumulativo = 0.0

    await db.commit()
    await db.refresh(man)
    return man
