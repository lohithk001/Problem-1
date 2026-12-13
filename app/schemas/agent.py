
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class AgentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    company_name: str = Field(min_length=2, max_length=150)
    industry: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=10)
    interests: str = Field(min_length=3)
    webhook_url: HttpUrl | None = None


class AgentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    company_name: str
    industry: str
    description: str
    interests: str
    trust_score: float
    is_active: bool
    created_at: datetime
