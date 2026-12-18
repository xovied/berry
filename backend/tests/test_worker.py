from uuid import UUID

from app.worker import tasks


def test_worker_error_marks_request_failed(monkeypatch) -> None:
    request_id = UUID("00000000-0000-0000-0000-000000000001")
    finished: list[tuple[UUID, str, str | None]] = []

    monkeypatch.setattr(tasks, "_get_request", lambda _id: ("QUEUED", "[error] broken request"))
    monkeypatch.setattr(tasks, "_claim_request", lambda _id: True)
    monkeypatch.setattr(tasks.time, "sleep", lambda _seconds: None)
    monkeypatch.setattr(
        tasks,
        "_finish_request",
        lambda _id, status, error_reason=None: finished.append((_id, status, error_reason)),
    )

    tasks.process_request.run(str(request_id))

    assert finished == [(request_id, "FAILED", "Simulated processing error")]
