# System Design – Healthcare Multi-Tenant REST API

## 1. Project Overview

The Healthcare Multi-Tenant REST API is designed for a healthcare organization operating multiple branches.

The system uses a shared MySQL database while ensuring that each branch can access only its own records.

The backend is developed using FastAPI, SQLAlchemy, and Python.

## 2. Architecture

The application follows a modular architecture:

1. **API Layer:** Handles HTTP requests and responses.
2. **Authentication Layer:** Verifies JWT tokens and identifies users.
3. **Authorization Layer:** Checks user roles and permissions.
4. **Service and Business Logic:** Handles application operations and validation.
5. **Database Layer:** Uses SQLAlchemy ORM to communicate with MySQL.
6. **Migration Layer:** Uses Alembic to manage database schema changes.

## 3. Database Design

The database contains five main entities.

### Branches

Stores healthcare branch information.

- id – Primary key
- name – Branch name
- address – Branch address
- city – Branch city

### Users

Stores administrator and staff account information.

- id – Primary key
- branch_id – Foreign key referencing branches
- name – User name
- email – Unique email address
- hashed_password – Hashed password
- role – Admin or staff
- is_active – Account status

### Patients

Stores patient information.

- id – Primary key
- branch_id – Foreign key referencing branches
- name – Patient name
- age – Patient age
- gender – Patient gender
- phone – Contact number
- deleted_at – Soft deletion timestamp
- deleted_by – User who deleted the record

### Doctors

Stores doctor information.

- id – Primary key
- branch_id – Foreign key referencing branches
- name – Doctor name
- specialization – Medical specialization
- phone – Contact number
- deleted_at – Soft deletion timestamp
- deleted_by – User who deleted the record

### Appointments

Stores appointment information.

- id – Primary key
- branch_id – Foreign key referencing branches
- patient_id – Referenced patient
- doctor_id – Referenced doctor
- appointment_date – Appointment date and time
- status – Scheduled, completed, or cancelled
- deleted_at – Soft deletion timestamp
- deleted_by – User who deleted the record

## 4. Multi-Tenant Isolation Strategy

The application uses a shared database with logical tenant separation.

Each authenticated user is associated with a branch.

The branch ID is obtained from the authenticated user and applied to database queries.

For example:

```python
db.query(Patient).filter(
    Patient.branch_id == current_user.branch_id
)
```

This ensures that users can access only records belonging to their own branch.

Composite foreign keys in the appointments table additionally ensure that a patient and doctor referenced by an appointment belong to the same branch.

## 5. Authentication and Authorization

### Authentication

- Users log in using their email and password.
- Passwords are stored using secure password hashing.
- Successful login generates a JWT access token.
- Protected endpoints require a valid Bearer token.

### Role-Based Access Control

Two roles are supported:

**Admin**
- Create records.
- View records.
- Update records.
- Soft-delete records.
- Restore deleted records.

**Staff**
- View records.
- Cannot perform administrator-only operations.

## 6. API Design

The REST API provides the following modules:

| Module | Operations |
|---|---|
| Authentication | Login |
| Patients | Create, list, retrieve, update, delete, restore |
| Doctors | Create, list, retrieve, update, delete, restore |
| Appointments | Create, list, retrieve, update, delete, restore |
| Branches | Retrieve branch information |
| Health | Health checks |

FastAPI automatically generates OpenAPI documentation and Swagger UI.

## 7. Validation and Error Handling

Pydantic schemas validate incoming request data.

Examples of validation include:

- Required fields.
- Valid age ranges.
- Valid phone number length.
- Valid appointment status.
- Positive patient and doctor IDs.

The API uses standardized error responses.

Example:

```json
{
  "error": {
    "code": "HTTP_404",
    "message": "Patient not found"
  }
}
```

Validation failures return HTTP 422 with a `VALIDATION_ERROR` code.

## 8. Pagination

List endpoints support pagination through:

- `page` – Requested page number.
- `page_size` – Number of records per page.

This reduces the amount of data returned in a single request.

## 9. Soft Deletion and Data Retention

The system uses soft deletion instead of permanent deletion for patient, doctor, and appointment records.

When a record is deleted:

- Its `deleted_at` field is populated.
- Its `deleted_by` field records the responsible user.
- The record remains stored in the database.
- It is excluded from normal active-record queries.

Administrators can restore records by clearing the deletion fields.

Healthcare records are intended to be retained for at least seven years. No automatic permanent-deletion process is implemented.

## 10. Database Migrations and Indexing

Alembic is used for database schema version control.

Indexes are created on important fields, including:

- Branch IDs in tenant-specific tables.
- Appointment dates.
- User branch IDs.

These indexes help improve query performance.

## 11. Important Edge Cases

The system handles the following situations:

1. Invalid or expired JWT tokens.
2. Unauthorized role access.
3. Access attempts to another branch's records.
4. Missing patient or doctor records.
5. Invalid request fields.
6. Appointments referencing records from another branch.
7. Access to soft-deleted records.
8. Attempts to restore records that are not deleted.

## 12. Testing Strategy

Pytest and FastAPI TestClient are used for automated testing.

An isolated in-memory SQLite database is used for API tests.

The test suite covers:

- Tenant isolation.
- Role-based access control.
- Pagination.
- Soft deletion and restoration.
- Request validation.
- Standardized error responses.

## 13. Conclusion

The system provides a modular and secure REST API for managing healthcare operations across multiple branches.

Its tenant-isolation strategy, JWT authentication, role-based permissions, database constraints, validation, and automated testing help protect branch-level data and maintain reliable healthcare records.

## Seven-Year Data Retention Policy

The healthcare system follows a minimum seven-year data-retention requirement.

- Patient, doctor, and appointment records are not physically deleted through the application.
- Delete operations use soft deletion by recording deletion metadata such as `deleted_at` and `deleted_by`.
- Soft-deleted records remain stored in the database and can be restored through the available restore functionality.
- Normal listing and retrieval operations exclude soft-deleted records where applicable.
- Tenant isolation applies to record access and restoration operations.

### Implementation Scope

The current implementation provides soft deletion and restoration, with no application-level physical purge operation. Records are therefore retained beyond the required seven-year minimum.

An automated retention monitoring or archival scheduler is not currently implemented and would be a future production enhancement.