"""
GET /api/v1/robots — flotta con filtri stato/struttura (Task #21 T3.1.1.1)
POST /api/v1/robots/{id}/assegna — assegnazione transazionale (Task #32 T3.1.2.2)
GET /api/v1/robots/disponibilita — % magazzino (Task #33 T3.1.3.1)
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente, require_operatore
from app.database import get_db
from app.models.robot import Robot, RobotStato
from app.models.struttura import Struttura
from app.models.sessione import Sessione
from app.models.user import Utente

router = APIRouter(prefix="/robots", tags=["robots"])


class RobotOut(BaseModel):
    id: int
    modello: str
    numero_serie: str
    stato: str
    W_soglia: float
    struttura_id: int | None
    struttura_nome: str | None
    W_corrente: float = 0.0

    model_config = {"from_attributes": True}


class AssegnaRequest(BaseModel):
    struttura_id: int | None = None
    struttura_nome: str | None = None


async def _resolve_struttura(
    db: AsyncSession,
    struttura_id: int | None,
    struttura_nome: str | None,
) -> tuple[int | None, str | None]:
    if struttura_id is not None:
        result = await db.execute(select(Struttura).where(Struttura.id == struttura_id))
        struttura = result.scalar_one_or_none()
        if not struttura:
            raise HTTPException(status_code=404, detail="Struttura non trovata")
        return struttura.id, struttura.nome
    if struttura_nome:
        result = await db.execute(select(Struttura).where(Struttura.nome == struttura_nome))
        struttura = result.scalar_one_or_none()
        if struttura:
            return struttura.id, struttura.nome
    return None, struttura_nome


class DisponibilitaOut(BaseModel):
    totale: int
    disponibili: int
    percentuale: float
    critico: bool


class StoricoUsuraPointOut(BaseModel):
    sessione_id: int
    ts_fine: str
    W_cumulativo: float


class StoricoUsuraOut(BaseModel):
    robot_id: int
    W_soglia: float
    storico: list[StoricoUsuraPointOut]


@router.get("", response_model=list[RobotOut])
async def list_robots(
    stato: str | None = Query(None),
    struttura_id: int | None = Query(None),
    struttura_nome: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[RobotOut]:
    q = select(Robot)
    if stato:
        q = q.where(Robot.stato == stato)
    if struttura_id is not None:
        q = q.where(Robot.struttura_id == struttura_id)
    if struttura_nome:
        q = q.where(Robot.struttura_nome == struttura_nome)
    result = await db.execute(q)
    robots = list(result.scalars().all())
    w_rows = await db.execute(
        select(Sessione.robot_id, func.max(Sessione.W_cumulativo))
        .where(Sessione.W_cumulativo.is_not(None))
        .group_by(Sessione.robot_id)
    )
    w_map = {robot_id: w for robot_id, w in w_rows.all()}
    return [
        RobotOut.model_validate(r).model_copy(
            update={"W_corrente": float(w_map.get(r.id) or 0.0)}
        )
        for r in robots
    ]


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
    struttura_id, struttura_nome = await _resolve_struttura(db, body.struttura_id, body.struttura_nome)
    robot.stato = RobotStato.IN_USO
    robot.struttura_id = struttura_id
    robot.struttura_nome = struttura_nome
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


@router.get("/{robot_id}/usura", response_model=StoricoUsuraOut)
async def storico_usura_robot(
    robot_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> StoricoUsuraOut:
    result = await db.execute(select(Robot).where(Robot.id == robot_id))
    robot = result.scalar_one_or_none()
    if not robot:
        raise HTTPException(status_code=404, detail="Robot non trovato")

    q = await db.execute(
        select(Sessione)
        .where(Sessione.robot_id == robot_id)
        .where(Sessione.W_cumulativo.is_not(None))
        .order_by(Sessione.ts_inizio.asc())
    )
    sessioni = q.scalars().all()
    return StoricoUsuraOut(
        robot_id=robot.id,
        W_soglia=robot.W_soglia,
        storico=[
            StoricoUsuraPointOut(
                sessione_id=s.id,
                ts_fine=s.ts_fine.isoformat() if s.ts_fine else s.ts_inizio.isoformat(),
                W_cumulativo=float(s.W_cumulativo or 0.0),
            )
            for s in sessioni
        ],
    )


class ComparazioneWOut(BaseModel):
    robot_id: int
    numero_serie: str
    W_corrente: float
    W_soglia: float
    W_percentuale: float


@router.get("/comparazione-usura", response_model=list[ComparazioneWOut])
async def comparazione_usura(
    struttura_id: int | None = Query(None),
    struttura_nome: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[ComparazioneWOut]:
    """API comparazione W index per gruppo robot (T3.2.2.1 #34)."""
    q = select(Robot)
    if struttura_id is not None:
        q = q.where(Robot.struttura_id == struttura_id)
    if struttura_nome:
        q = q.where(Robot.struttura_nome == struttura_nome)
    result = await db.execute(q)
    robots = result.scalars().all()

    out = []
    for robot in robots:
        last_q = await db.execute(
            select(Sessione)
            .where(Sessione.robot_id == robot.id)
            .where(Sessione.W_cumulativo.is_not(None))
            .order_by(Sessione.ts_inizio.desc())
            .limit(1)
        )
        last_sess = last_q.scalar_one_or_none()
        W = last_sess.W_cumulativo if last_sess else 0.0
        out.append(ComparazioneWOut(
            robot_id=robot.id,
            numero_serie=robot.numero_serie,
            W_corrente=W,
            W_soglia=robot.W_soglia,
            W_percentuale=round(W / robot.W_soglia * 100, 1),
        ))
    return sorted(out, key=lambda x: x.W_percentuale, reverse=True)


@router.get("/usura/comparazione", response_model=list[ComparazioneWOut])
async def comparazione_usura_alias(
    struttura_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current: Utente = Depends(require_operatore),
) -> list[ComparazioneWOut]:
    # Alias compatibile con il frontend legacy.
    return await comparazione_usura(struttura_id=struttura_id, db=db, _=current)
