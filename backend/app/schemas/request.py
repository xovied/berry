from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models import RequestStatus


class RequestCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


class RequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str
    status: RequestStatus
    error_reason: str | None
    created_at: datetime
    updated_at: datetime


class RequestListResponse(BaseModel):
    items: list[RequestRead]
    page: int
    page_size: int
    total: int


class RequestStatusUpdate(BaseModel):
    status: RequestStatus
    error_reason: str | None = None
