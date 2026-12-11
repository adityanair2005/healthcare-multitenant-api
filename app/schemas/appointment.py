
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AppointmentCreate(BaseModel):
    patient_id: int = Field(gt=0)
    doctor_id: int = Field(gt=0)
    appointment_date: datetime
    status: str = Field(default="scheduled", pattern="^(scheduled|completed|cancelled)$")


class AppointmentUpdate(BaseModel):
    patient_id: int | None = Field(default=None, gt=0)
    doctor_id: int | None = Field(default=None, gt=0)
    appointment_date: datetime | None = None
    status: str | None = Field(
        default=None,
        pattern="^(scheduled|completed|cancelled)$",
    )


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    branch_id: int
    patient_id: int
    doctor_id: int
    appointment_date: datetime
    status: str
    deleted_at: datetime | None
    created_at: datetime
