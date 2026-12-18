import pytest
from httpx import ASGITransport, AsyncClient

from app.api.requests import process_request
from app.main import app


@pytest.mark.asyncio
async def test_create_list_and_get_request(monkeypatch) -> None:
    # The queue is tested separately; this integration test focuses on the REST API.
    monkeypatch.setattr(process_request, "delay", lambda _request_id: None)

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        create_response = await client.post(
            "/api/requests",
            json={"title": "API test", "description": "Created through API"},
        )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["status"] == "queued"
    request_id = created["id"]

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        list_response = await client.get("/api/requests", params={"status": "queued"})
        get_response = await client.get(f"/api/requests/{request_id}")

    assert list_response.status_code == 200
    assert list_response.json()["total"] >= 1
    assert get_response.status_code == 200
    assert get_response.json()["id"] == request_id
