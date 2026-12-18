import logging
import time
from uuid import UUID

import psycopg
from celery import Task

from app.config import get_settings
from app.worker.celery_app import celery_app

logger = logging.getLogger(__name__)


def _get_request(request_id: UUID) -> tuple[str, str] | None:
    with psycopg.connect(get_settings().psycopg_database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT status, title FROM requests WHERE id = %s",
                (request_id,),
            )
            return cursor.fetchone()


def _claim_request(request_id: UUID) -> bool:
    with psycopg.connect(get_settings().psycopg_database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE requests
                SET status = 'PROCESSING', updated_at = now()
                WHERE id = %s AND status = 'QUEUED'
                """,
                (request_id,),
            )
            return cursor.rowcount == 1


def _finish_request(request_id: UUID, status: str, error_reason: str | None = None) -> None:
    with psycopg.connect(get_settings().psycopg_database_url) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE requests
                SET status = %s, error_reason = %s, updated_at = now()
                WHERE id = %s AND status = 'PROCESSING'
                """,
                (status, error_reason, request_id),
            )


class RetryableTask(Task):
    autoretry_for = (psycopg.OperationalError,)
    retry_backoff = True
    max_retries = 3


@celery_app.task(bind=True, base=RetryableTask, name="process_request")
def process_request(self: Task, request_id: str) -> None:
    request_uuid = UUID(request_id)
    request = _get_request(request_uuid)
    if request is None:
        logger.warning("Request %s does not exist", request_id)
        return

    current_status, title = request
    if current_status in {"DONE", "FAILED"}:
        logger.info("Request %s already finished with status %s", request_id, current_status)
        return

    if not _claim_request(request_uuid):
        logger.info("Request %s was already claimed", request_id)
        return

    try:
        time.sleep(3)
        if "[error]" in title.lower():
            raise ValueError("Simulated processing error")
        _finish_request(request_uuid, "DONE")
        logger.info("Request %s processed successfully", request_id)
    except ValueError as exc:
        _finish_request(request_uuid, "FAILED", str(exc))
        logger.exception("Request %s processing failed", request_id)
