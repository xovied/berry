from httpx import ASGITransport, AsyncClient

import pytest

from app.main import app


@pytest.mark.asyncio
async def test_health_reports_available_dependencies(monkeypatch) -> None:
    class FakeSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def execute(self, _query):
            return None

    class FakeRedis:
        async def ping(self):
            return True

        async def aclose(self):
            return None

    monkeypatch.setattr("app.main.SessionLocal", lambda: FakeSession())
    monkeypatch.setattr("app.main.Redis.from_url", lambda _url: FakeRedis())

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
