from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.reports.send_weekly_report")
def send_weekly_report() -> dict:
    # Business logic implemented by Backend engineer (T3.2.3.2)
    return {"status": "stub"}
