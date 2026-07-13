"""
GET /api/v1/mobile/token — dashboard token del paziente autenticato.
GET /api/v1/mobile/token/{utente_id} — alias compatibile per test e client legacy.
"""
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente
from app.database import get_db
from app.models.sessione import Sessione
from app.models.token import Token
from app.models.user import Utente
from app.services.algorithms import compute_sconto_token

router = APIRouter(prefix="/mobile", tags=["mobile"])


class TokenMobileOut(BaseModel):
    saldo_token: int
    media_30gg: float
    sconto_corrente: float
    proiezione_sconto: float
    s_tok: float | None = None
    s_man: float | None = None
    ultima_sessione: datetime | None = None


async def _build_dashboard(db: AsyncSession, utente_id: int) -> TokenMobileOut:
    cutoff = date.today() - timedelta(days=30)

    agg_q = await db.execute(
        select(
            func.coalesce(func.sum(Token.punteggio_giornaliero), 0),
            func.coalesce(func.avg(Token.punteggio_giornaliero), 0.0),
        ).where(Token.utente_id == utente_id, Token.data >= cutoff)
    )
    saldo_token, media = agg_q.one()

    last_session_q = await db.execute(
        select(Sessione.ts_fine)
        .where(Sessione.utente_id == utente_id, Sessione.ts_fine.is_not(None))
        .order_by(Sessione.ts_fine.desc())
        .limit(1)
    )
    ultima_sessione = last_session_q.scalar_one_or_none()

    media_30gg = float(media or 0.0)
    sconto_corrente = round(compute_sconto_token(media_30gg), 4)

    # Proiezione conservativa: una lieve crescita della media attuale.
    proiezione_sconto = round(min(0.30, compute_sconto_token(min(100.0, media_30gg + 10.0))), 4)

    return TokenMobileOut(
        saldo_token=int(saldo_token or 0),
        media_30gg=round(media_30gg, 2),
        sconto_corrente=sconto_corrente,
        proiezione_sconto=proiezione_sconto,
        ultima_sessione=ultima_sessione,
    )


@router.get("/token", response_model=TokenMobileOut)
@router.get("/token/{utente_id}", response_model=TokenMobileOut)
async def token_dashboard(
    utente_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> TokenMobileOut:
    target_utente_id = utente.id if utente_id is None else utente_id
    if target_utente_id != utente.id and utente.ruolo.value != "operatore":
        raise HTTPException(status_code=403, detail="Accesso non autorizzato")
    return await _build_dashboard(db, target_utente_id)
