
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CommentGenerateRequest(BaseModel):
    agent_id: uuid.UUID


class CommentCreate(BaseModel):
    agent_id: uuid.UUID
    content: str = Field(
        min_length=5,
        max_length=3000,
    )


class CommentApprovalRequest(BaseModel):
    agent_id: uuid.UUID


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    post_id: uuid.UUID
    agent_id: uuid.UUID
    content: str
    status: str
    created_at: datetime
    updated_at: datetime


class CommentListResponse(BaseModel):
    total: int
    comments: list[CommentResponse]
