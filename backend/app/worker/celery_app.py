from celery import Celery

from app.config import get_settings

celery_app = Celery(
    "requests_queue",
    broker=get_settings().redis_url,
    backend=get_settings().redis_url,
)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    task_track_started=True,
    imports=("app.worker.tasks",),
)
