from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class WorkspaceResponse(BaseModel):
    id: UUID
    name: str
    email: str


class DatasetList(BaseModel):
    items: list[dict[str, str]]


class HealthResponse(BaseModel):
    status: str

