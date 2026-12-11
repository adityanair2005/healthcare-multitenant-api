
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DoctorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    specialization: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=10, max_length=20)


class DoctorUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    specialization: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, min_length=10, max_length=20)


class DoctorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    branch_id: int
    name: str
    specialization: str
    phone: str
    deleted_at: datetime | None
    created_at: datetime
