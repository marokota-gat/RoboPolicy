from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.notifications.send_payment_reminder")
def send_payment_reminder() -> dict:
    # Business logic implemented by Backend engineer (T4.2.3.2)
    return {"status": "stub"}


@celery_app.task(name="app.workers.tasks.notifications.check_patient_inactivity")
def check_patient_inactivity() -> dict:
    # Business logic implemented by Backend engineer (T4.3.3.1)
    return {"status": "stub"}
