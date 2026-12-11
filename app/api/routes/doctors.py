
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.database import get_db
from app.models import Doctor, User
from app.schemas.doctor import (
    DoctorCreate,
    DoctorUpdate,
    DoctorResponse,
)


router = APIRouter(prefix="/doctors", tags=["Doctors"])


# Create Doctor - Admin only
@router.post(
    "/",
    response_model=DoctorResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_doctor(
    doctor_data: DoctorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    doctor = Doctor(
        **doctor_data.model_dump(),
        branch_id=current_user.branch_id,
    )

    db.add(doctor)
    db.commit()
    db.refresh(doctor)

    return doctor


# List Doctors - Any authenticated user
@router.get("/")
def list_doctors(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Doctor).filter(
        Doctor.branch_id == current_user.branch_id,
        Doctor.deleted_at.is_(None),
    )

    total = query.count()

    doctors = (
        query.order_by(Doctor.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": doctors,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# Get Doctor - Any authenticated user
@router.get("/{doctor_id}", response_model=DoctorResponse)
def get_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id,
        Doctor.branch_id == current_user.branch_id,
        Doctor.deleted_at.is_(None),
    ).first()

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found",
        )

    return doctor


# Update Doctor - Admin only
@router.patch("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(
    doctor_id: int,
    doctor_data: DoctorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id,
        Doctor.branch_id == current_user.branch_id,
        Doctor.deleted_at.is_(None),
    ).first()

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found",
        )

    updates = doctor_data.model_dump(exclude_unset=True)

    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=422,
            detail="Doctor fields cannot be null",
        )

    for field, value in updates.items():
        setattr(doctor, field, value)

    db.commit()
    db.refresh(doctor)

    return doctor


# Delete Doctor - Admin only (Soft Delete)
@router.delete("/{doctor_id}")
def delete_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id,
        Doctor.branch_id == current_user.branch_id,
        Doctor.deleted_at.is_(None),
    ).first()

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found",
        )

    doctor.deleted_at = datetime.now(timezone.utc)
    doctor.deleted_by = current_user.id

    db.commit()

    return {"message": "Doctor moved to deleted records"}


# Restore Doctor - Admin only
@router.patch("/{doctor_id}/restore")
def restore_doctor(
    doctor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    doctor = db.query(Doctor).filter(
        Doctor.id == doctor_id,
        Doctor.branch_id == current_user.branch_id,
        Doctor.deleted_at.is_not(None),
    ).first()

    if not doctor:
        raise HTTPException(
            status_code=404,
            detail="Deleted doctor not found",
        )

    doctor.deleted_at = None
    doctor.deleted_by = None

    db.commit()

    return {"message": "Doctor restored successfully"}
