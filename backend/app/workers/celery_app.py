from celery import Celery
from celery.schedules import crontab

from app.config import settings

celery_app = Celery(
    "robopolicy",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "app.workers.tasks.payments",
        "app.workers.tasks.reports",
        "app.workers.tasks.notifications",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Rome",
    enable_utc=True,
    task_routes={
        "app.workers.tasks.payments.*": {"queue": "payments"},
        "app.workers.tasks.notifications.*": {"queue": "notifications"},
        "app.workers.tasks.reports.*": {"queue": "default"},
    },
    beat_schedule={
        # T2.3.3 — retry pagamenti falliti (ogni ora)
        "retry-failed-payments": {
            "task": "app.workers.tasks.payments.retry_failed_payments",
            "schedule": crontab(minute=0),
        },
        # T3.2.3 — report settimanale (lunedì 08:00)
        "weekly-report": {
            "task": "app.workers.tasks.reports.send_weekly_report",
            "schedule": crontab(hour=8, minute=0, day_of_week=1),
        },
        # T4.2.3 — preavviso addebito -3 giorni (ogni giorno 09:00)
        "payment-reminder-3days": {
            "task": "app.workers.tasks.notifications.send_payment_reminder",
            "schedule": crontab(hour=9, minute=0),
        },
        # T4.3.3 — controllo inattività paziente (ogni notte 02:00)
        "inactivity-check": {
            "task": "app.workers.tasks.notifications.check_patient_inactivity",
            "schedule": crontab(hour=2, minute=0),
        },
    },
)
