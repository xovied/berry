from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Request, RequestStatus
from app.schemas.request import RequestCreate, RequestListResponse, RequestRead, RequestStatusUpdate
from app.services.status import InvalidStatusTransition, validate_transition
from app.worker.tasks import process_request

router = APIRouter(prefix="/api/requests", tags=["requests"])


@router.post("", response_model=RequestRead, status_code=status.HTTP_201_CREATED)
async def create_request(
    payload: RequestCreate,
    session: AsyncSession = Depends(get_session),
) -> Request:
    request = Request(
        title=payload.title,
        description=payload.description,
        status=RequestStatus.QUEUED,
    )
    session.add(request)
    await session.commit()
    await session.refresh(request)
    process_request.delay(str(request.id))
    return request


@router.get("", response_model=RequestListResponse)
async def list_requests(
    status_filter: RequestStatus | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
) -> RequestListResponse:
    query = select(Request)
    count_query = select(func.count()).select_from(Request)

    if status_filter is not None:
        query = query.where(Request.status == status_filter)
        count_query = count_query.where(Request.status == status_filter)

    total = (await session.execute(count_query)).scalar_one()
    query = query.order_by(Request.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    items = list((await session.execute(query)).scalars().all())

    return RequestListResponse(items=items, page=page, page_size=page_size, total=total)


@router.get("/{request_id}", response_model=RequestRead)
async def get_request(
    request_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> Request:
    request = await session.get(Request, request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return request


@router.patch("/{request_id}/status", response_model=RequestRead)
async def update_request_status(
    request_id: UUID,
    payload: RequestStatusUpdate,
    session: AsyncSession = Depends(get_session),
) -> Request:
    request = await session.get(Request, request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="Request not found")

    try:
        validate_transition(request.status, payload.status)
    except InvalidStatusTransition as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    request.status = payload.status
    request.error_reason = payload.error_reason
    await session.commit()
    await session.refresh(request)
    return request
