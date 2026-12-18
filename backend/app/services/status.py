from app.models import RequestStatus

ALLOWED_TRANSITIONS: dict[RequestStatus, set[RequestStatus]] = {
    RequestStatus.QUEUED: {RequestStatus.PROCESSING},
    RequestStatus.PROCESSING: {RequestStatus.DONE, RequestStatus.FAILED},
    RequestStatus.DONE: set(),
    RequestStatus.FAILED: set(),
}


class InvalidStatusTransition(ValueError):
    pass


def validate_transition(current: RequestStatus, target: RequestStatus) -> None:
    if target not in ALLOWED_TRANSITIONS[current]:
        raise InvalidStatusTransition(f"Transition {current} -> {target} is not allowed")
