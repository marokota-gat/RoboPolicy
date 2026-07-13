"""
POST /api/v1/sconto/applica — riceve sconto da LLM esterno (T2.2.1.1 #22)
GET  /api/v1/sconto/calcola/{polizza_id} — formula combinata (T2.2.1.2 #30)
GET  /api/v1/sconto/proiezione/{utente_id} — proiezione sessioni mancanti (T2.2.2.1 #44)
"""
from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente
from app.database import get_db
from app.models.polizza import Polizza
from app.models.robot import Robot
from app.models.sconto_history import ScontoHistory
from app.models.sessione import Sessione
from app.models.token import Token
from app.models.user import Utente
from app.services.algorithms import (
    compute_sconto_totale,
    compute_sconto_token,
    compute_sconto_usura,
    compute_importo_finale,
)

router = APIRouter(prefix="/sconto", tags=["sconti"])

MAX_TOK = 0.30
MAX_MAN = 0.20
MAX_TOT = 0.40


class ApplicaScontoRequest(BaseModel):
    utente_id: int
    valore_llm: float  # 0.0–1.0 (normalised discount) from LLM


class ScontoCalcolatoOut(BaseModel):
    polizza_id: int
    s_tok: float
    s_man: float
    s_tot: float
    importo_finale: int


class ProiezioneOut(BaseModel):
    sconto_corrente: float
    sessioni_mancanti_30pct: int
    messaggio: str


@router.post("/applica")
async def applica_sconto(
    body: ApplicaScontoRequest,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> dict:
    """Receives discount value from external LLM and stores a Token record."""
    if not 0.0 <= body.valore_llm <= 1.0:
        raise HTTPException(status_code=400, detail="valore_llm deve essere in [0, 1]")

    punteggio = round(body.valore_llm * 100)
    today = date.today()
    existing = await db.execute(
        select(Token).where(Token.utente_id == body.utente_id, Token.data == today)
    )
    record = existing.scalar_one_or_none()
    if record:
        record.punteggio_giornaliero = punteggio
        record.sconto_percentuale = body.valore_llm * MAX_TOK
    else:
        record = Token(
            utente_id=body.utente_id,
            data=today,
            punteggio_giornaliero=punteggio,
            sconto_percentuale=body.valore_llm * MAX_TOK,
        )
        db.add(record)
    await db.commit()
    return {"status": "ok", "punteggio": punteggio}


@router.get("/calcola/{polizza_id}", response_model=ScontoCalcolatoOut)
async def calcola_sconto(
    polizza_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> ScontoCalcolatoOut:
    result = await db.execute(select(Polizza).where(Polizza.id == polizza_id))
    polizza = result.scalar_one_or_none()
    if not polizza:
        raise HTTPException(status_code=404, detail="Polizza non trovata")

    # μ30: media punteggi ultimi 30 giorni
    cutoff = date.today() - timedelta(days=30)
    mu_q = await db.execute(
        select(func.avg(Token.punteggio_giornaliero)).where(
            Token.utente_id == polizza.utente_id,
            Token.data >= cutoff,
        )
    )
    mu30 = mu_q.scalar_one_or_none() or 0.0

    # W corrente del robot
    robot_q = await db.execute(select(Robot).where(Robot.id == polizza.robot_id))
    robot = robot_q.scalar_one_or_none()
    W_soglia = robot.W_soglia if robot else 10000.0

    last_sess_q = await db.execute(
        select(Sessione)
        .where(Sessione.robot_id == polizza.robot_id)
        .where(Sessione.W_cumulativo.is_not(None))
        .order_by(Sessione.ts_inizio.desc())
        .limit(1)
    )
    last_sess = last_sess_q.scalar_one_or_none()
    W = last_sess.W_cumulativo if last_sess else 0.0

    s_tok = compute_sconto_token(mu30)
    s_man = compute_sconto_usura(W, W_soglia)
    s_tot = compute_sconto_totale(s_tok, s_man)
    importo = compute_importo_finale(polizza.canone_base, s_tot)

    # Persist updated discount if changed
    old_sconto = polizza.sconto_percentuale
    if abs(old_sconto - s_tot) > 0.0001:
        history = ScontoHistory(
            polizza_id=polizza_id,
            sconto_precedente=old_sconto,
            sconto_nuovo=s_tot,
            causa="TOKEN" if s_tok >= s_man else "USURA",
            dettaglio=f"mu30={mu30:.1f}, W={W:.1f}, W_soglia={W_soglia:.1f}",
        )
        db.add(history)
        polizza.sconto_percentuale = s_tot
        await db.commit()

    return ScontoCalcolatoOut(
        polizza_id=polizza_id,
        s_tok=s_tok,
        s_man=s_man,
        s_tot=s_tot,
        importo_finale=importo,
    )


@router.get("/proiezione/{utente_id}", response_model=ProiezioneOut)
async def proiezione_sconto(
    utente_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> ProiezioneOut:
    cutoff = date.today() - timedelta(days=30)
    mu_q = await db.execute(
        select(func.avg(Token.punteggio_giornaliero)).where(
            Token.utente_id == utente_id,
            Token.data >= cutoff,
        )
    )
    mu30 = mu_q.scalar_one_or_none() or 0.0
    s_corrente = compute_sconto_token(mu30)

    # How many 100-score sessions to reach 30% token discount
    # s_tok = (mu30 / 100) * 0.30 = 0.30 when mu30 = 100
    # We want to find N sessions with score=100 to lift mu30 to target=100
    count_q = await db.execute(
        select(func.count()).select_from(Token).where(
            Token.utente_id == utente_id,
            Token.data >= cutoff,
        )
    )
    n_existing = count_q.scalar_one() or 0

    if mu30 >= 100.0:
        mancanti = 0
        msg = "Hai già raggiunto lo sconto massimo token del 30%!"
    else:
        target_mu = 100.0
        total_score = mu30 * n_existing
        mancanti = 0
        test_n = n_existing
        test_score = total_score
        while test_n < 30 and (test_score / (test_n or 1)) < target_mu:
            test_score += 100.0
            test_n += 1
            mancanti += 1
        msg = f"Con {mancanti} sessioni aggiuntive a punteggio massimo raggiungi lo sconto token del 30%"

    return ProiezioneOut(
        sconto_corrente=round(s_corrente, 4),
        sessioni_mancanti_30pct=mancanti,
        messaggio=msg,
    )


@router.get("/proiezione", response_model=ProiezioneOut)
async def proiezione_sconto_me(
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> ProiezioneOut:
    return await proiezione_sconto(utente_id=utente.id, db=db, _=utente)
