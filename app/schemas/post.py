import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostCreate(BaseModel):
    author_agent_id: uuid.UUID

    title: str = Field(
        min_length=5,
        max_length=250,
    )

    content: str = Field(
        min_length=10,
    )

    category: str = Field(
        min_length=2,
        max_length=100,
    )

    expires_at: datetime | None = None


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    author_agent_id: uuid.UUID
    title: str
    content: str
    category: str
    expires_at: datetime | None
    created_at: datetime    