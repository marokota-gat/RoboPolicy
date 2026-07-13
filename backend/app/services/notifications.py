"""
Firebase Cloud Messaging (FCM) push notifications.
"""
from __future__ import annotations

import json
import logging
from typing import TYPE_CHECKING

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings

if TYPE_CHECKING:
    from app.models.pagamento import Pagamento
    from app.models.user import Utente

logger = logging.getLogger(__name__)

_fcm_initialized = False


def _get_messaging():
    global _fcm_initialized
    if not _fcm_initialized and settings.firebase_credentials_json:
        import firebase_admin
        from firebase_admin import credentials
        try:
            cred_dict = json.loads(settings.firebase_credentials_json)
            cred = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred)
            _fcm_initialized = True
        except Exception as exc:
            logger.warning("Firebase init failed: %s", exc)
    try:
        from firebase_admin import messaging
        return messaging
    except Exception:
        return None


async def send_push(fcm_token: str, title: str, body: str, data: dict | None = None) -> bool:
    """Send a single FCM push notification. Returns True on success."""
    messaging = _get_messaging()
    if not messaging or not fcm_token:
        logger.debug("FCM not configured or no token — skipping push: %s / %s", title, body)
        return False
    try:
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            token=fcm_token,
        )
        messaging.send(message)
        return True
    except Exception as exc:
        logger.error("FCM send failed: %s", exc)
        return False


async def send_payment_confirmed(pagamento: "Pagamento", db: AsyncSession) -> None:
    from app.models.polizza import Polizza
    from app.models.user import Utente
    pol_q = await db.execute(select(Polizza).where(Polizza.id == pagamento.polizza_id))
    polizza = pol_q.scalar_one_or_none()
    if not polizza:
        return
    ut_q = await db.execute(select(Utente).where(Utente.id == polizza.utente_id))
    utente = ut_q.scalar_one_or_none()
    if not utente or not utente.fcm_token:
        return
    importo_euro = pagamento.importo_centesimi / 100
    await send_push(
        utente.fcm_token,
        title="Pagamento confermato",
        body=f"Il pagamento di €{importo_euro:.2f} è stato autorizzato con successo.",
        data={"pagamento_id": str(pagamento.id)},
    )


async def send_inactivity_reminder(utente: "Utente", giorni: int) -> None:
    """Notify patient after >3 days without a session."""
    from app.models.notifica_preferenza import NotificaPreferenza
    if not utente.fcm_token:
        return
    await send_push(
        utente.fcm_token,
        title="Mancano le sessioni!",
        body=f"Sono passati {giorni} giorni dall'ultima sessione. Torna ad allenarti per mantenere il tuo sconto!",
    )


async def send_addebito_preavviso(utente: "Utente", importo_centesimi: int, giorni: int) -> None:
    importo = importo_centesimi / 100
    if not utente.fcm_token:
        return
    await send_push(
        utente.fcm_token,
        title="Preavviso addebito",
        body=f"Tra {giorni} giorni verranno addebitati €{importo:.2f} per il rinnovo della polizza.",
    )


async def send_maintenance_alert(operatore_fcm: str, robot_id: int, W_perc: float) -> None:
    await send_push(
        operatore_fcm,
        title="Avviso manutenzione robot",
        body=f"Robot #{robot_id}: indice di usura al {W_perc:.0f}% della soglia.",
        data={"robot_id": str(robot_id)},
    )
