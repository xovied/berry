import pytest

from app.models import RequestStatus
from app.services.status import InvalidStatusTransition, validate_transition


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (RequestStatus.QUEUED, RequestStatus.PROCESSING),
        (RequestStatus.PROCESSING, RequestStatus.DONE),
        (RequestStatus.PROCESSING, RequestStatus.FAILED),
    ],
)
def test_allowed_status_transitions(current: RequestStatus, target: RequestStatus) -> None:
    validate_transition(current, target)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (RequestStatus.QUEUED, RequestStatus.DONE),
        (RequestStatus.DONE, RequestStatus.PROCESSING),
        (RequestStatus.FAILED, RequestStatus.DONE),
    ],
)
def test_invalid_status_transitions(current: RequestStatus, target: RequestStatus) -> None:
    with pytest.raises(InvalidStatusTransition):
        validate_transition(current, target)
