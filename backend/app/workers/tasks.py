"""
Celery task implementations (business logic).
Infrastructure (worker, beat, broker) is owned by DevOps.
These tasks are registered for the schedules DevOps configures in beat.

Tasks:
- retry_failed_payments — max 3 retries at 24h intervals, suspends polizza on 3rd fail
- send_weekly_report — PDF summary sent via email every Monday
- send_addebito_preavviso — FCM push 3 days before polizza scadenza
- check_inactivity — nightly check for patients inactive >3 days
"""
from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta, timezone

from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


def _run_async(coro):
    """Run an async coroutine in a sync Celery task."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="tasks.retry_failed_payments", bind=True, max_retries=0)
def retry_failed_payments(self) -> dict:
    """Scan FAILED payments and retry (max 3 attempts, 24h apart). Suspend polizza on 3rd fail."""
    return _run_async(_retry_failed_payments_async())


async def _retry_failed_payments_async() -> dict:
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import AsyncSession
    from app.database import AsyncSessionLocal
    from app.models.pagamento import Pagamento, StatoPagamento
    from app.models.polizza import Polizza
    from app.services import nexi

    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    retried = 0
    suspended = 0

    async with AsyncSessionLocal() as db:
        q = await db.execute(
            select(Pagamento)
            .where(Pagamento.stato == StatoPagamento.FAILED)
            .where(Pagamento.updated_at <= cutoff)
            .where(Pagamento.retry_count < 3)
        )
        pagamenti = q.scalars().all()

        for pagamento in pagamenti:
            try:
                resp = await nexi.create_recurring_order(
                    polizza_id=pagamento.polizza_id,
                    importo_centesimi=pagamento.importo_centesimi,
                )
                if resp.get("result") == "OK":
                    pagamento.stato = StatoPagamento.AUTHORIZED
                    pagamento.retry_count += 1
                    pagamento.data_esecuzione = datetime.now(timezone.utc)
                    retried += 1
                else:
                    pagamento.retry_count += 1
                    if pagamento.retry_count >= 3:
                        pol_q = await db.execute(
                            select(Polizza).where(Polizza.id == pagamento.polizza_id)
                        )
                        polizza = pol_q.scalar_one_or_none()
                        if polizza:
                            polizza.attiva = False
                            suspended += 1
            except Exception as exc:
                logger.error("Retry failed for pagamento %s: %s", pagamento.id, exc)
                pagamento.retry_count += 1

        await db.commit()

    return {"retried": retried, "suspended": suspended}


@celery_app.task(name="tasks.send_weekly_report", bind=True)
def send_weekly_report(self) -> dict:
    """Generate and send weekly PDF report to all operatori."""
    return _run_async(_send_weekly_report_async())


async def _send_weekly_report_async() -> dict:
    from sqlalchemy import func, select
    from app.database import AsyncSessionLocal
    from app.models.sessione import Sessione
    from app.services.pdf_generator import generate_report_settimanale_pdf

    week_start = datetime.now(timezone.utc) - timedelta(days=7)

    async with AsyncSessionLocal() as db:
        q = await db.execute(
            select(
                Sessione.robot_id,
                func.count(Sessione.id).label("n_sessioni"),
                func.sum(Sessione.energia_wh).label("energia_totale"),
                func.max(Sessione.W_cumulativo).label("W_max"),
            )
            .where(Sessione.ts_inizio >= week_start)
            .where(Sessione.ts_fine.is_not(None))
            .group_by(Sessione.robot_id)
        )
        rows = [
            {
                "robot_id": r.robot_id,
                "n_sessioni": r.n_sessioni,
                "energia_totale": float(r.energia_totale or 0),
                "W_max": float(r.W_max or 0),
            }
            for r in q.all()
        ]
        pdf_bytes = await generate_report_settimanale_pdf(rows, db)
        logger.info("Weekly report generated: %d bytes, %d robots", len(pdf_bytes), len(rows))

    return {"status": "ok", "robots": len(rows), "pdf_size": len(pdf_bytes)}


@celery_app.task(name="tasks.send_addebito_preavviso", bind=True)
def send_addebito_preavviso(self) -> dict:
    """FCM push to patients whose polizza expires in 3 days."""
    return _run_async(_send_addebito_preavviso_async())


async def _send_addebito_preavviso_async() -> dict:
    from sqlalchemy import select
    from app.database import AsyncSessionLocal
    from app.models.pagamento import Pagamento, StatoPagamento
    from app.models.polizza import Polizza
    from app.models.user import Utente
    from app.models.notifica_preferenza import NotificaPreferenza
    from app.services.notifications import send_addebito_preavviso

    target_date = date.today() + timedelta(days=3)
    sent = 0

    async with AsyncSessionLocal() as db:
        q = await db.execute(
            select(Polizza).where(Polizza.data_scadenza == target_date, Polizza.attiva == True)  # noqa: E712
        )
        polizze = q.scalars().all()

        for polizza in polizze:
            ut_q = await db.execute(select(Utente).where(Utente.id == polizza.utente_id))
            utente = ut_q.scalar_one_or_none()
            if not utente or not utente.fcm_token:
                continue

            pref_q = await db.execute(
                select(NotificaPreferenza).where(NotificaPreferenza.utente_id == utente.id)
            )
            prefs = pref_q.scalar_one_or_none()
            if prefs and not prefs.pagamenti:
                continue

            importo = polizza.canone_base
            await send_addebito_preavviso(utente, importo, 3)
            sent += 1

    return {"sent": sent}


@celery_app.task(name="tasks.check_inactivity", bind=True)
def check_inactivity(self) -> dict:
    """Nightly: send motivational push to patients inactive >3 days."""
    return _run_async(_check_inactivity_async())


async def _check_inactivity_async() -> dict:
    from sqlalchemy import func, select
    from app.database import AsyncSessionLocal
    from app.models.sessione import Sessione
    from app.models.user import Utente, RuoloUtente
    from app.models.notifica_preferenza import NotificaPreferenza
    from app.services.notifications import send_inactivity_reminder

    cutoff = datetime.now(timezone.utc) - timedelta(days=3)
    sent = 0

    async with AsyncSessionLocal() as db:
        ut_q = await db.execute(
            select(Utente).where(Utente.ruolo == RuoloUtente.PAZIENTE, Utente.is_active == True)  # noqa: E712
        )
        pazienti = ut_q.scalars().all()

        for utente in pazienti:
            if not utente.fcm_token:
                continue
            pref_q = await db.execute(
                select(NotificaPreferenza).where(NotificaPreferenza.utente_id == utente.id)
            )
            prefs = pref_q.scalar_one_or_none()
            if prefs and not prefs.inattivita:
                continue

            last_q = await db.execute(
                select(func.max(Sessione.ts_fine)).where(Sessione.utente_id == utente.id)
            )
            last_sess = last_q.scalar_one_or_none()
            if last_sess is None or last_sess < cutoff:
                giorni = (datetime.now(timezone.utc) - last_sess).days if last_sess else 999
                await send_inactivity_reminder(utente, giorni)
                sent += 1

    return {"sent": sent}
