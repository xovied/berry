# Очередь обращений

Тестовое fullstack-приложение: пользователь создаёт обращение, backend ставит его в очередь, а Celery worker асинхронно обрабатывает запись и обновляет статус.

## Стек

- FastAPI и SQLAlchemy
- PostgreSQL
- Celery и Redis
- React, TypeScript и Vite
- Alembic

## Запуск

Требуется установленный Docker Desktop.

```bash
docker compose up --build
```

После запуска:

- frontend: http://localhost:3000
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- health-check: http://localhost:8000/health

Frontend обращается к API через nginx-прокси по относительному пути `/api`, поэтому для демонстрации достаточно открыть только `http://localhost:3000`.

Миграция базы запускается автоматически при старте API.

Для добавления демонстрационных записей выполните после запуска базы:

```bash
docker compose exec api python -m app.seed
```

Seed добавляет записи со статусами `queued`, `done` и `failed` и безопасен при повторном запуске.

## Локальный запуск backend

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Worker запускается отдельной командой:

```bash
celery -A app.worker.celery_app worker --loglevel=info
```

## API

```text
POST  /api/requests
GET   /api/requests?status=queued&page=1&page_size=20
GET   /api/requests/{id}
PATCH /api/requests/{id}/status
```

Разрешённые переходы статусов:

```text
queued → processing
processing → done
processing → failed
```

Недопустимый переход возвращает `409`, ошибка валидации — `422`.

## Обработка

После создания обращение получает статус `queued`, затем Celery worker переводит его в `processing`. Обработка занимает 3 секунды.

Для демонстрации ошибки создайте обращение с `[error]` в заголовке. Оно завершится со статусом `failed` и причиной ошибки.

Повторная обработка завершённых обращений не выполняется. Переход в `processing` защищён условным обновлением `WHERE status = 'QUEUED'`.

## Тесты

```bash
cd backend
pytest
```

Тесты покрывают переходы статусов, ошибку воркера, health-check и интеграционный сценарий API. В проверенном Docker-окружении результат: `9 passed`.

## CI

GitHub Actions запускает сборку frontend и backend-тесты на каждый push в `main` и pull request.

## Компромиссы

- Авторизация не добавлялась, поскольку её нет в требованиях.
- Обработка имитируется задержкой, а не внешней бизнес-логикой.
- Для интерфейса используется polling раз в 2 секунды вместо WebSocket.
- LLM-категоризация, метрики и CI оставлены за рамками обязательного минимума.

## Использование ИИ

ИИ использовался для ускорения создания каркаса, типовых конфигураций и тестов. Архитектура, переходы статусов, идемпотентность и сценарии проверки должны быть проверены и объяснены автором проекта.
