from datetime import datetime, timezone
from uuid import uuid4

import psycopg

from app.config import get_settings


SEED_REQUESTS = [
    ("Демо: ожидает обработки", "Тестовая запись в очереди", "QUEUED", None),
    ("Демо: обработано", "Тестовая успешно обработанная запись", "DONE", None),
    ("Демо: ошибка", "Тестовая запись с ошибкой", "FAILED", "Демонстрационная ошибка"),
]


def seed() -> None:
    now = datetime.now(timezone.utc)
    with psycopg.connect(get_settings().psycopg_database_url) as connection:
        with connection.cursor() as cursor:
            for title, description, status, error_reason in SEED_REQUESTS:
                cursor.execute("SELECT 1 FROM requests WHERE title = %s", (title,))
                if cursor.fetchone() is not None:
                    continue
                cursor.execute(
                    """
                    INSERT INTO requests
                        (id, title, description, status, error_reason, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (uuid4(), title, description, status, error_reason, now, now),
                )
    print("Seed completed")


if __name__ == "__main__":
    seed()
