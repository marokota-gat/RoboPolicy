"""
GET /api/v1/robots — flotta con filtri stato/struttura (Task #21 T3.1.1.1)
POST /api/v1/robots/{id}/assegna — assegnazione transazionale (Task #32 T3.1.2.2)
GET /api/v1/robots/disponibilita — % magazzino (Task #33 T3.1.3.1)
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente, require_operatore
from app.database import get_db
from app.models.robot import Robot, RobotStato
from app.models.user import Utente

router = APIRouter(prefix="/robots", tags=["robots"])


class RobotOut(BaseModel):
    id: int
    modello: str
    numero_serie: str
    stato: str
    W_soglia: float
    struttura_nome: str | None

    model_config = {"from_attributes": True}


class AssegnaRequest(BaseModel):
    struttura_nome: str


class DisponibilitaOut(BaseModel):
    totale: int
    disponibili: int
    percentuale: float
    critico: bool


@router.get("", response_model=list[RobotOut])
async def list_robots(
    stato: str | None = Query(None),
    struttura_nome: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[Robot]:
    q = select(Robot)
    if stato:
        q = q.where(Robot.stato == stato)
    if struttura_nome:
        q = q.where(Robot.struttura_nome == struttura_nome)
    result = await db.execute(q)
    return list(result.scalars().all())


@router.post("/{robot_id}/assegna", response_model=RobotOut)
async def assegna_robot(
    robot_id: int,
    body: AssegnaRequest,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> Robot:
    result = await db.execute(select(Robot).where(Robot.id == robot_id))
    robot = result.scalar_one_or_none()
    if not robot:
        raise HTTPException(status_code=404, detail="Robot non trovato")
    if robot.stato != RobotStato.DISPONIBILE:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Robot non disponibile (stato: {robot.stato})",
        )
    robot.stato = RobotStato.IN_USO
    robot.struttura_nome = body.struttura_nome
    await db.commit()
    await db.refresh(robot)
    return robot


@router.get("/disponibilita", response_model=DisponibilitaOut)
async def disponibilita(
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> DisponibilitaOut:
    totale_q = await db.execute(select(func.count()).select_from(Robot))
    totale = totale_q.scalar_one() or 0
    disp_q = await db.execute(
        select(func.count()).select_from(Robot).where(Robot.stato == RobotStato.DISPONIBILE)
    )
    disponibili = disp_q.scalar_one() or 0
    pct = (disponibili / totale * 100) if totale else 0.0
    return DisponibilitaOut(
        totale=totale,
        disponibili=disponibili,
        percentuale=round(pct, 1),
        critico=pct < 20.0,
    )
