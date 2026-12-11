
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.db.database import get_db
from app.models import Patient, User
from app.schemas.patient import (
    PatientCreate,
    PatientUpdate,
    PatientResponse,
)


router = APIRouter(prefix="/patients", tags=["Patients"])


# Create Patient - Admin only
@router.post(
    "/",
    response_model=PatientResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_patient(
    patient_data: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    patient = Patient(
        **patient_data.model_dump(),
        branch_id=current_user.branch_id,
    )

    db.add(patient)
    db.commit()
    db.refresh(patient)

    return patient


# List Patients - Any authenticated user
@router.get("/")
def list_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Patient).filter(
        Patient.branch_id == current_user.branch_id,
        Patient.deleted_at.is_(None),
    )

    total = query.count()

    patients = (
        query.order_by(Patient.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "items": patients,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# Get Patient - Any authenticated user
@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.branch_id == current_user.branch_id,
        Patient.deleted_at.is_(None),
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient not found",
        )

    return patient


# Update Patient - Admin only
@router.patch("/{patient_id}", response_model=PatientResponse)
def update_patient(
    patient_id: int,
    patient_data: PatientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.branch_id == current_user.branch_id,
        Patient.deleted_at.is_(None),
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient not found",
        )

    updates = patient_data.model_dump(exclude_unset=True)

    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=422,
            detail="Patient fields cannot be null",
        )

    for field, value in updates.items():
        setattr(patient, field, value)

    db.commit()
    db.refresh(patient)

    return patient


# Delete Patient - Admin only (Soft Delete)
@router.delete("/{patient_id}")
def delete_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.branch_id == current_user.branch_id,
        Patient.deleted_at.is_(None),
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient not found",
        )

    patient.deleted_at = datetime.now(timezone.utc)
    patient.deleted_by = current_user.id

    db.commit()

    return {"message": "Patient moved to deleted records"}


# Restore Patient - Admin only
@router.patch("/{patient_id}/restore")
def restore_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.branch_id == current_user.branch_id,
        Patient.deleted_at.is_not(None),
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Deleted patient not found",
        )

    patient.deleted_at = None
    patient.deleted_by = None

    db.commit()

    return {"message": "Patient restored successfully"}
