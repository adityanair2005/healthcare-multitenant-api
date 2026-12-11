
import pytest
from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.base import Base
from app.db.database import get_db
from app.core.security import create_access_token, hash_password
from app.models import Branch, User, Patient, Doctor, Appointment


# Separate in-memory database for automated tests
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture
def test_environment():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    # Create two branches
    branch_a = Branch(
        name="Test Branch A",
        address="Satellite, Ahmedabad",
        city="Ahmedabad",
    )

    branch_b = Branch(
        name="Test Branch B",
        address="Navrangpura, Ahmedabad",
        city="Ahmedabad",
    )

    db.add_all([branch_a, branch_b])
    db.commit()
    db.refresh(branch_a)
    db.refresh(branch_b)

    # Create administrators for both branches
    admin_a = User(
        branch_id=branch_a.id,
        name="Admin A",
        email="admin.a@test.com",
        hashed_password=hash_password("TestPassword123"),
        role="admin",
    )

    admin_b = User(
        branch_id=branch_b.id,
        name="Admin B",
        email="admin.b@test.com",
        hashed_password=hash_password("TestPassword123"),
        role="admin",
    )

    # Create a staff user in Branch A
    staff_a = User(
        branch_id=branch_a.id,
        name="Staff A",
        email="staff.a@test.com",
        hashed_password=hash_password("TestPassword123"),
        role="staff",
    )

    db.add_all([admin_a, admin_b, staff_a])
    db.commit()

    db.refresh(admin_a)
    db.refresh(admin_b)
    db.refresh(staff_a)

    # Create patient and doctor in Branch A
    patient = Patient(
        branch_id=branch_a.id,
        name="Test Patient",
        age=30,
        gender="Male",
        phone="9876543210",
    )

    doctor = Doctor(
        branch_id=branch_a.id,
        name="Test Doctor",
        specialization="Cardiology",
        phone="9876543211",
    )

    db.add_all([patient, doctor])
    db.commit()

    db.refresh(patient)
    db.refresh(doctor)

    # Create an appointment in Branch A
    appointment = Appointment(
        branch_id=branch_a.id,
        patient_id=patient.id,
        doctor_id=doctor.id,
        appointment_date=datetime(2026, 12, 15, 10, 0),
        status="scheduled",
    )

    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    # Save IDs for tests
    patient_id = patient.id
    doctor_id = doctor.id
    appointment_id = appointment.id
    branch_a_id = branch_a.id

    # Generate authentication tokens
    token_a = create_access_token({"sub": str(admin_a.id)})
    token_b = create_access_token({"sub": str(admin_b.id)})
    staff_token = create_access_token({"sub": str(staff_a.id)})

    db.close()

    # Override database dependency
    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield {
            "client": client,
            "headers_a": {"Authorization": f"Bearer {token_a}"},
            "headers_b": {"Authorization": f"Bearer {token_b}"},
            "headers_staff": {"Authorization": f"Bearer {staff_token}"},
            "patient_id": patient_id,
            "doctor_id": doctor_id,
            "appointment_id": appointment_id,
            "branch_a_id": branch_a_id,
        }

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


# TENANT ISOLATION TESTS

# Test 1: Branch B cannot access Branch A patient
def test_branch_b_cannot_access_branch_a_patient(test_environment):
    client = test_environment["client"]

    response = client.get(
        f"/patients/{test_environment['patient_id']}",
        headers=test_environment["headers_b"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["message"] == "Patient not found"


# Test 2: Branch B patient list does not show Branch A patients
def test_branch_b_patient_list_does_not_show_branch_a_patients(test_environment):
    client = test_environment["client"]

    response = client.get(
        "/patients/",
        headers=test_environment["headers_b"],
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0
    assert response.json()["items"] == []


# Test 3: Branch B cannot access Branch A doctor
def test_branch_b_cannot_access_branch_a_doctor(test_environment):
    client = test_environment["client"]

    response = client.get(
        f"/doctors/{test_environment['doctor_id']}",
        headers=test_environment["headers_b"],
    )

    assert response.status_code == 404


# Test 4: Branch B cannot access Branch A branch details
def test_branch_b_cannot_access_branch_a_branch_details(test_environment):
    client = test_environment["client"]

    response = client.get(
        f"/branches/{test_environment['branch_a_id']}",
        headers=test_environment["headers_b"],
    )

    assert response.status_code == 404


# Test 5: Branch B cannot access Branch A appointment
def test_branch_b_cannot_access_branch_a_appointment(test_environment):
    client = test_environment["client"]

    response = client.get(
        f"/appointments/{test_environment['appointment_id']}",
        headers=test_environment["headers_b"],
    )

    assert response.status_code == 404


# ROLE-BASED ACCESS CONTROL TESTS

# Test 6: Staff can view patients
def test_staff_can_view_patients(test_environment):
    client = test_environment["client"]

    response = client.get(
        "/patients/",
        headers=test_environment["headers_staff"],
    )

    assert response.status_code == 200
    assert response.json()["total"] == 1


# Test 7: Staff cannot create patients
def test_staff_cannot_create_patients(test_environment):
    client = test_environment["client"]

    response = client.post(
        "/patients/",
        headers=test_environment["headers_staff"],
        json={
            "name": "New Patient",
            "age": 25,
            "gender": "Male",
            "phone": "9876543212",
        },
    )

    assert response.status_code == 403


# Test 8: Staff cannot update patients
def test_staff_cannot_update_patients(test_environment):
    client = test_environment["client"]

    response = client.patch(
        f"/patients/{test_environment['patient_id']}",
        headers=test_environment["headers_staff"],
        json={
            "name": "Updated Patient",
        },
    )

    assert response.status_code == 403


# Test 9: Staff cannot delete patients
def test_staff_cannot_delete_patients(test_environment):
    client = test_environment["client"]

    response = client.delete(
        f"/patients/{test_environment['patient_id']}",
        headers=test_environment["headers_staff"],
    )

    assert response.status_code == 403


# PAGINATION AND SOFT DELETE TESTS

# Test 10: Patient list supports pagination
def test_patient_list_pagination(test_environment):
    client = test_environment["client"]

    response = client.get(
        "/patients/?page=1&page_size=1",
        headers=test_environment["headers_a"],
    )

    assert response.status_code == 200
    assert response.json()["page"] == 1
    assert response.json()["page_size"] == 1
    assert response.json()["total"] == 1


# Test 11: Admin can soft-delete a patient
def test_admin_can_soft_delete_patient(test_environment):
    client = test_environment["client"]

    response = client.delete(
        f"/patients/{test_environment['patient_id']}",
        headers=test_environment["headers_a"],
    )

    assert response.status_code == 200

    # Deleted patient should no longer appear in normal listing
    list_response = client.get(
        "/patients/",
        headers=test_environment["headers_a"],
    )

    assert list_response.status_code == 200
    assert list_response.json()["total"] == 0


# Test 12: Admin can restore a soft-deleted patient
def test_admin_can_restore_patient(test_environment):
    client = test_environment["client"]

    patient_id = test_environment["patient_id"]

    # First soft-delete the patient
    delete_response = client.delete(
        f"/patients/{patient_id}",
        headers=test_environment["headers_a"],
    )

    assert delete_response.status_code == 200

    # Restore the patient
    restore_response = client.patch(
        f"/patients/{patient_id}/restore",
        headers=test_environment["headers_a"],
    )

    assert restore_response.status_code == 200

    # Confirm patient is visible again
    get_response = client.get(
        f"/patients/{patient_id}",
        headers=test_environment["headers_a"],
    )

    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Test Patient"


# INPUT VALIDATION TESTS

# Test 13: API rejects an invalid patient age
def test_api_rejects_invalid_patient_age(test_environment):
    client = test_environment["client"]

    response = client.post(
        "/patients/",
        headers=test_environment["headers_a"],
        json={
            "name": "Invalid Patient",
            "age": 150,
            "gender": "Male",
            "phone": "9876543212",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


# Test 14: API rejects a patient request with missing required fields
def test_api_rejects_missing_patient_fields(test_environment):
    client = test_environment["client"]

    response = client.post(
        "/patients/",
        headers=test_environment["headers_a"],
        json={
            "age": 25,
            "gender": "Male",
        },
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
