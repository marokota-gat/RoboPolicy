"""
CRUD Pazienti (T3.3.1.1 #13)
GET  /api/v1/pazienti/cerca — ricerca ottimizzata (T3.3.2.1 #35)
GET  /api/v1/pazienti/{id}/dashboard — aggregator endpoint (T3.3.3.2 #36)
GET  /api/v1/pazienti/{id}/aggregato — payload completo per FE B2B
"""
import secrets
from datetime import date, datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_utente, require_operatore
from app.core.security import hash_password
from app.database import get_db
from app.models.notifica_preferenza import NotificaPreferenza
from app.models.pagamento import Pagamento
from app.models.polizza import Polizza
from app.models.sessione import Sessione
from app.models.struttura import Struttura
from app.models.token import Token
from app.models.user import RuoloUtente, Utente
from app.services.algorithms import compute_sconto_token

router = APIRouter(prefix="/pazienti", tags=["pazienti"])


class CreaUtenteRequest(BaseModel):
    email: EmailStr
    # Creazione da operatore B2B: password auto-generata se assente
    password: Optional[str] = None
    nome: str
    cognome: str
    codice_fiscale: Optional[str] = None
    struttura_id: Optional[int] = None
    struttura_nome: Optional[str] = None
    data_nascita: Optional[date] = None
    telefono: Optional[str] = None  # non persistito: nessuna colonna dedicata
    robot_id: Optional[int] = None  # assegnazione robot gestita via polizza


class UtenteOut(BaseModel):
    id: int
    email: str
    nome: str
    cognome: str
    ruolo: str
    is_active: bool
    codice_fiscale: Optional[str]
    struttura_id: Optional[int]
    struttura_nome: Optional[str]
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class RicercaPazienteOut(BaseModel):
    id: int
    nome: str
    cognome: str
    codice_fiscale: Optional[str]
    struttura: Optional[str]


class PaginatedPazientiOut(BaseModel):
    items: list[UtenteOut]
    total: int
    page: int
    size: int


class PazienteDashboard(BaseModel):
    paziente: UtenteOut
    n_sessioni: int
    ultimo_token: Optional[int]
    polizza_attiva: Optional[dict]
    n_pagamenti: int


class SessioneAggOut(BaseModel):
    id: int
    ts_inizio: datetime
    ts_fine: Optional[datetime]
    energia_wh: Optional[float]
    W_cumulativo: Optional[float]


class PolizzaAggOut(BaseModel):
    id: int
    utente_id: int
    robot_id: int
    tipologia: str
    canone_base: int
    sconto_percentuale: float
    data_inizio: date
    data_scadenza: Optional[date]
    stato: str


class PagamentoAggOut(BaseModel):
    id: int
    polizza_id: int
    importo_centesimi: int
    nexi_payment_id: Optional[str]
    stato: str
    data_esecuzione: Optional[datetime]


class TokenSummaryOut(BaseModel):
    saldo_corrente: int
    media_30gg: float
    sconto_corrente: float


class PazienteAggregatoOut(BaseModel):
    paziente: UtenteOut
    polizza: Optional[PolizzaAggOut]
    sessioni: list[SessioneAggOut]
    pagamenti: list[PagamentoAggOut]
    token_summary: TokenSummaryOut


class NotifichePreferenzeOut(BaseModel):
    utente_id: int
    push_preavviso_addebito: bool
    push_conferma_pagamento: bool
    push_inattivita: bool


class NotifichePreferenzeIn(BaseModel):
    push_preavviso_addebito: bool
    push_conferma_pagamento: bool
    push_inattivita: bool


def _pref_to_api(pref: NotificaPreferenza, utente_id: int) -> NotifichePreferenzeOut:
    return NotifichePreferenzeOut(
        utente_id=utente_id,
        push_preavviso_addebito=pref.promemoria,
        push_conferma_pagamento=pref.pagamenti,
        push_inattivita=pref.inattivita,
    )


async def _resolve_struttura(
    db: AsyncSession,
    struttura_id: Optional[int],
    struttura_nome: Optional[str],
) -> tuple[Optional[int], Optional[str]]:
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


@router.post("", response_model=UtenteOut, status_code=status.HTTP_201_CREATED)
async def crea_paziente(
    body: CreaUtenteRequest,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> Utente:
    existing = await db.execute(select(Utente).where(Utente.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Email già registrata")

    resolved_id, resolved_nome = await _resolve_struttura(db, body.struttura_id, body.struttura_nome)
    utente = Utente(
        email=body.email,
        hashed_password=hash_password(body.password or secrets.token_urlsafe(12)),
        nome=body.nome,
        cognome=body.cognome,
        ruolo=RuoloUtente.PAZIENTE,
        codice_fiscale=body.codice_fiscale,
        data_nascita=(
            datetime(body.data_nascita.year, body.data_nascita.month, body.data_nascita.day, tzinfo=timezone.utc)
            if body.data_nascita
            else None
        ),
        struttura_id=resolved_id,
        struttura_nome=resolved_nome,
    )
    db.add(utente)
    await db.commit()
    await db.refresh(utente)
    return utente


@router.get("", response_model=PaginatedPazientiOut)
async def list_pazienti(
    page: int = 1,
    size: int = 20,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> PaginatedPazientiOut:
    q_total = await db.execute(
        select(func.count()).select_from(Utente).where(Utente.ruolo == RuoloUtente.PAZIENTE)
    )
    total = int(q_total.scalar_one() or 0)
    q = await db.execute(
        select(Utente)
        .where(Utente.ruolo == RuoloUtente.PAZIENTE)
        .order_by(Utente.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    return PaginatedPazientiOut(
        items=list(q.scalars().all()),
        total=total,
        page=page,
        size=size,
    )


@router.get("/cerca", response_model=list[RicercaPazienteOut])
async def cerca_paziente(
    q: str = Query(..., min_length=2),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[RicercaPazienteOut]:
    pattern = f"%{q}%"
    result = await db.execute(
        select(Utente)
        .where(Utente.ruolo == RuoloUtente.PAZIENTE)
        .where(
            or_(
                Utente.nome.ilike(pattern),
                Utente.cognome.ilike(pattern),
                Utente.codice_fiscale.ilike(pattern),
                Utente.email.ilike(pattern),
            )
        )
        .limit(20)
    )
    return [
        RicercaPazienteOut(
            id=p.id,
            nome=p.nome,
            cognome=p.cognome,
            codice_fiscale=p.codice_fiscale,
            struttura=p.struttura_nome,
        )
        for p in result.scalars().all()
    ]


@router.get("/search", response_model=list[RicercaPazienteOut])
async def search_paziente_alias(
    q: str = Query(..., min_length=2),
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(require_operatore),
) -> list[RicercaPazienteOut]:
    return await cerca_paziente(q=q, db=db, _=_)


@router.get("/me/notifiche-preferenze", response_model=NotifichePreferenzeOut)
async def get_notifiche_preferenze(
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> NotifichePreferenzeOut:
    result = await db.execute(
        select(NotificaPreferenza).where(NotificaPreferenza.utente_id == utente.id)
    )
    pref = result.scalar_one_or_none()
    if not pref:
        pref = NotificaPreferenza(
            utente_id=utente.id,
            promemoria=True,
            pagamenti=True,
            inattivita=False,
            attivita=True,
        )
        db.add(pref)
        await db.commit()
        await db.refresh(pref)
    return _pref_to_api(pref, utente.id)


@router.put("/me/notifiche-preferenze", response_model=NotifichePreferenzeOut)
async def update_notifiche_preferenze(
    body: NotifichePreferenzeIn,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> NotifichePreferenzeOut:
    result = await db.execute(
        select(NotificaPreferenza).where(NotificaPreferenza.utente_id == utente.id)
    )
    pref = result.scalar_one_or_none()
    if not pref:
        pref = NotificaPreferenza(utente_id=utente.id)
        db.add(pref)
    pref.promemoria = body.push_preavviso_addebito
    pref.pagamenti = body.push_conferma_pagamento
    pref.inattivita = body.push_inattivita
    pref.attivita = body.push_preavviso_addebito
    await db.commit()
    await db.refresh(pref)
    return _pref_to_api(pref, utente.id)


@router.post("/me/fcm-token")
async def save_fcm_token(
    body: dict,
    db: AsyncSession = Depends(get_db),
    utente: Utente = Depends(get_current_utente),
) -> dict:
    utente.fcm_token = body.get("token")
    await db.commit()
    return {"status": "ok"}


@router.get("/{paziente_id}", response_model=UtenteOut)
async def get_paziente(
    paziente_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> Utente:
    result = await db.execute(select(Utente).where(Utente.id == paziente_id))
    paziente = result.scalar_one_or_none()
    if not paziente or paziente.ruolo != RuoloUtente.PAZIENTE:
        raise HTTPException(status_code=404, detail="Paziente non trovato")
    return paziente


@router.get("/{paziente_id}/dashboard", response_model=PazienteDashboard)
async def paziente_dashboard(
    paziente_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> PazienteDashboard:
    result = await db.execute(select(Utente).where(Utente.id == paziente_id))
    paziente = result.scalar_one_or_none()
    if not paziente or paziente.ruolo != RuoloUtente.PAZIENTE:
        raise HTTPException(status_code=404, detail="Paziente non trovato")

    sess_q = await db.execute(
        select(Sessione).where(Sessione.utente_id == paziente_id).order_by(Sessione.ts_inizio.desc())
    )
    sessioni = sess_q.scalars().all()

    tok_q = await db.execute(
        select(Token.punteggio_giornaliero)
        .where(Token.utente_id == paziente_id)
        .order_by(Token.data.desc())
        .limit(1)
    )
    ultimo_token = tok_q.scalar_one_or_none()

    pol_q = await db.execute(
        select(Polizza)
        .where(Polizza.utente_id == paziente_id, Polizza.attiva == True)  # noqa: E712
        .order_by(Polizza.data_inizio.desc())
        .limit(1)
    )
    polizza = pol_q.scalar_one_or_none()

    pag_q = await db.execute(
        select(Pagamento)
        .join(Polizza)
        .where(Polizza.utente_id == paziente_id)
    )
    n_pag = len(pag_q.scalars().all())

    return PazienteDashboard(
        paziente=paziente,  # type: ignore[arg-type]
        n_sessioni=len(sessioni),
        ultimo_token=ultimo_token,
        polizza_attiva={
            "id": polizza.id,
            "tipologia": polizza.tipologia.value,
            "canone_base": polizza.canone_base,
            "sconto_percentuale": polizza.sconto_percentuale,
        }
        if polizza
        else None,
        n_pagamenti=n_pag,
    )


@router.get("/{paziente_id}/aggregato", response_model=PazienteAggregatoOut)
async def paziente_aggregato(
    paziente_id: int,
    db: AsyncSession = Depends(get_db),
    _: Utente = Depends(get_current_utente),
) -> PazienteAggregatoOut:
    result = await db.execute(select(Utente).where(Utente.id == paziente_id))
    paziente = result.scalar_one_or_none()
    if not paziente or paziente.ruolo != RuoloUtente.PAZIENTE:
        raise HTTPException(status_code=404, detail="Paziente non trovato")

    sess_q = await db.execute(
        select(Sessione).where(Sessione.utente_id == paziente_id).order_by(Sessione.ts_inizio.desc())
    )
    sessioni = list(sess_q.scalars().all())

    cutoff = date.today() - timedelta(days=30)
    tok_total_q = await db.execute(
        select(func.coalesce(func.sum(Token.punteggio_giornaliero), 0)).where(Token.utente_id == paziente_id)
    )
    saldo_corrente = int(tok_total_q.scalar_one() or 0)

    tok_avg_q = await db.execute(
        select(func.coalesce(func.avg(Token.punteggio_giornaliero), 0.0))
        .where(Token.utente_id == paziente_id)
        .where(Token.data >= cutoff)
    )
    media_30gg = float(tok_avg_q.scalar_one() or 0.0)

    pol_q = await db.execute(
        select(Polizza)
        .where(Polizza.utente_id == paziente_id, Polizza.attiva == True)  # noqa: E712
        .order_by(Polizza.data_inizio.desc())
        .limit(1)
    )
    polizza = pol_q.scalar_one_or_none()

    pag_q = await db.execute(
        select(Pagamento)
        .join(Polizza)
        .where(Polizza.utente_id == paziente_id)
        .order_by(Pagamento.id.desc())
    )
    pagamenti = list(pag_q.scalars().all())

    return PazienteAggregatoOut(
        paziente=UtenteOut.model_validate(paziente),
        polizza=PolizzaAggOut.model_validate(polizza) if polizza else None,
        sessioni=[SessioneAggOut.model_validate(s) for s in sessioni],
        pagamenti=[PagamentoAggOut.model_validate(p) for p in pagamenti],
        token_summary=TokenSummaryOut(
            saldo_corrente=saldo_corrente,
            media_30gg=round(media_30gg, 2),
            sconto_corrente=round(compute_sconto_token(media_30gg), 4),
        ),
    )
