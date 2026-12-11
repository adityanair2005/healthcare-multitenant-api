# Healthcare Multi-Tenant REST API

## Project Overview

The Healthcare Multi-Tenant REST API is a secure backend application designed for a multi-branch healthcare management system.

It supports multiple healthcare branches using a shared database while ensuring that each branch can access only its own data.

The application is developed using Python, FastAPI, SQLAlchemy, and MySQL.

## Key Features

- **Multi-Tenant Architecture:** Branch-level data isolation.
- **Authentication:** Secure login using JWT tokens.
- **Role-Based Access Control:** Separate permissions for administrators and staff.
- **Patient Management:** Create, view, update, soft-delete, and restore patient records.
- **Doctor Management:** Manage doctor information.
- **Appointment Management:** Create and manage appointments.
- **Branch Management:** Access branch-specific information.
- **Database Migrations:** Alembic-based schema management.
- **Input Validation:** Pydantic-based request validation.
- **Pagination:** Paginated API responses.
- **Consistent Error Responses:** Standardized error format.
- **API Documentation:** Interactive Swagger UI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| MySQL | Database |
| SQLAlchemy | ORM |
| Alembic | Database migrations |
| JWT | Authentication |
| Pydantic | Data validation |
| Pytest | Automated testing |

## Project Structure

```text
healthcare-multitenant-api/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── patients.py
│   │   │   ├── doctors.py
│   │   │   ├── appointments.py
│   │   │   └── branches.py
│   │   └── deps.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── db/
│   │   ├── base.py
│   │   └── database.py
│   │
│   ├── models/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── migrations/
├── tests/
├── .env
├── alembic.ini
├── requirements.txt
├── seed.py
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd healthcare-multitenant-api
```

### 2. Create a Virtual Environment

```bash
py -3.11 -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the MySQL Database

Open MySQL Command Line Client and execute:

```sql
CREATE DATABASE healthcare_db;
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/healthcare_db
SECRET_KEY=YOUR_LONG_RANDOM_SECRET
```

Replace the database password and secret key with your own values.

Never upload `.env` or expose your secret key.

### 6. Apply Database Migrations

```bash
alembic upgrade head
```

### 7. Create Demo Branches and Users

```bash
python seed.py
```

### 8. Start the API Server

```bash
uvicorn app.main:app --reload --port 8010
```

## API Documentation

Once the server is running, open:

- Swagger UI: http://127.0.0.1:8010/docs
- ReDoc: http://127.0.0.1:8010/redoc
- OpenAPI JSON: http://127.0.0.1:8010/openapi.json

## Authentication

The API uses JWT Bearer authentication.

Login endpoint:

`POST /auth/login`

Demo administrator accounts:

| Branch | Email | Password |
|---|---|---|
| Branch A | admin.a@healthcare.com | AdminA@123 |
| Branch B | admin.b@healthcare.com | AdminB@123 |

Use the returned access token in the Swagger Authorize option.

These are development demo credentials. Change them before any production deployment.

## API Modules

| Module | Available Operations |
|---|---|
| Authentication | Login |
| Patients | Create, list, retrieve, update, delete, restore |
| Doctors | Create, list, retrieve, update, delete, restore |
| Appointments | Create, list, retrieve, update, delete, restore |
| Branches | Retrieve own branch and branch details |
| Health | Root and health-check endpoints |

## Multi-Tenant Data Isolation

Every patient, doctor, and appointment query is restricted using the authenticated user's branch ID.

The branch ID is obtained from the authenticated user rather than trusted from client input.

Composite foreign keys also ensure that appointments cannot reference patients or doctors belonging to another branch.

## Role-Based Permissions

- **Admin:** Can create, update, soft-delete, and restore records.
- **Staff:** Can view records but cannot perform administrator-only operations.

## Data Retention and Soft Deletion

The application uses soft deletion for patient, doctor, and appointment records.

- Records are not physically removed when deleted.
- Deleted records can be restored by an administrator.
- The retention policy requires healthcare records to be preserved for at least seven years.
- No automatic permanent-deletion or purge process is implemented.

Production deployment must enforce the retention policy through appropriate operational and backup procedures.

## Running Automated Tests

Run:

```bash
pytest -v
```

The automated tests cover:

- Branch-level tenant isolation.
- Patient, doctor, appointment, and branch access restrictions.
- Role-based permissions.
- Pagination.
- Soft deletion and restoration.
- Request validation.
- Standardized error responses.

## Security Notes

- Passwords are stored as hashes.
- JWT tokens protect authenticated endpoints.
- Branch-level access restrictions are enforced on database queries.
- Environment variables are used for sensitive configuration.
- Role-based authorization protects administrative operations.

## Project Status

The backend API includes authentication, multi-tenant data isolation, CRUD operations, role-based access control, database migrations, validation, pagination, and automated tests.

**Developed as a Healthcare Multi-Tenant REST API project.**

## Frontend – CareFlow Dashboard

The project includes a React-based healthcare dashboard called CareFlow.

### Run the Backend

Open a terminal in the project root:

```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8010
```

Backend API: `http://127.0.0.1:8010`

Swagger documentation: `http://127.0.0.1:8010/docs`

### Run the Frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend dashboard: `http://localhost:5173/`

### Demo Login Credentials

| Branch | Email | Password |
|---|---|---|
| Branch A | admin.a@healthcare.com | AdminA@123 |
| Branch B | admin.b@healthcare.com | AdminB@123 |

These are demonstration credentials for the local project.

## Seven-Year Data Retention Policy

The application follows a minimum seven-year data-retention requirement.

- Records are not physically deleted through the application.
- Delete operations use soft deletion with `deleted_at` and `deleted_by` metadata.
- Soft-deleted records remain stored and can be restored through the available restore functionality.
- Normal retrieval operations exclude soft-deleted records where applicable.
- Tenant isolation applies to record access and restoration.

The current implementation provides soft deletion and restoration, with no application-level physical purge operation. Records are therefore retained beyond the required seven-year minimum.

Automated retention monitoring or archival scheduling is not currently implemented and is a possible future production enhancement.