from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.payments.retry_failed_payments", bind=True, max_retries=3)
def retry_failed_payments(self) -> dict:
    # Business logic implemented by Backend engineer (T2.3.3.2)
    return {"status": "stub"}
