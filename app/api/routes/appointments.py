
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.database import get_db
from app.models import Appointment, Patient, Doctor, User
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentUpdate,
    AppointmentResponse,
)


router = APIRouter(prefix="/appointments", tags=["Appointments"])


def validate_references(db, branch_id, patient_id, doctor_id):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.branch_id == branch_id,
        Patient.deleted_at.is_(None),
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient not found in your branch",
        )

    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id,
        Doctor.branch_id == branch_id,
        Doctor.deleted_at.is_(None),
    ).first()

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found in your branch",
        )


# Create Appointment - Admin only
@router.post(
    "/",
    response_model=AppointmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_appointment(
    appointment_data: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    validate_references(
        db,
        current_user.branch_id,
        appointment_data.patient_id,
        appointment_data.doctor_id,
    )

    appointment = Appointment(
        **appointment_data.model_dump(),
        branch_id=current_user.branch_id,
    )

    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    return appointment


# List Appointments - Any authenticated user
@router.get("/")
def list_appointments(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Appointment).filter(
        Appointment.branch_id == current_user.branch_id,
        Appointment.deleted_at.is_(None),
    )

    total = query.count()

    appointments = (
        query.order_by(Appointment.appointment_date.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": appointments,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# Get Appointment - Any authenticated user
@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.branch_id == current_user.branch_id,
        Appointment.deleted_at.is_(None),
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found",
        )

    return appointment


# Update Appointment - Admin only
@router.patch("/{appointment_id}", response_model=AppointmentResponse)
def update_appointment(
    appointment_id: int,
    appointment_data: AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.branch_id == current_user.branch_id,
        Appointment.deleted_at.is_(None),
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found",
        )

    updates = appointment_data.model_dump(exclude_unset=True)

    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=422,
            detail="Appointment fields cannot be null",
        )

    patient_id = updates.get("patient_id", appointment.patient_id)
    doctor_id = updates.get("doctor_id", appointment.doctor_id)

    if "patient_id" in updates or "doctor_id" in updates:
        validate_references(
            db,
            current_user.branch_id,
            patient_id,
            doctor_id,
        )

    for field, value in updates.items():
        setattr(appointment, field, value)

    db.commit()
    db.refresh(appointment)

    return appointment


# Delete Appointment - Admin only (Soft Delete)
@router.delete("/{appointment_id}")
def delete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.branch_id == current_user.branch_id,
        Appointment.deleted_at.is_(None),
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found",
        )

    appointment.deleted_at = datetime.now(timezone.utc)
    appointment.deleted_by = current_user.id

    db.commit()

    return {"message": "Appointment moved to deleted records"}


# Restore Appointment - Admin only
@router.patch("/{appointment_id}/restore")
def restore_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.branch_id == current_user.branch_id,
        Appointment.deleted_at.is_not(None),
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Deleted appointment not found",
        )

    appointment.deleted_at = None
    appointment.deleted_by = None

    db.commit()

    return {"message": "Appointment restored successfully"}
