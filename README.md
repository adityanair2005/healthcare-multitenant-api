# Healthcare Multi-Tenant REST API

## Project Overview

The Healthcare Multi-Tenant REST API is a secure backend application designed for a multi-branch healthcare management system.

It enables multiple healthcare branches to operate using a shared database while ensuring that each branch can access only its own data.

The application is built using Python, FastAPI, SQLAlchemy, and MySQL. It provides authentication, role-based access control, patient management, doctor management, appointment management, and branch-level data isolation.

The project also includes a React-based frontend dashboard called **CareFlow** for interacting with the API.

## Key Features

- **Multi-Tenant Architecture:** Branch-level data isolation using a shared database.
- **JWT Authentication:** Secure authentication using JSON Web Tokens.
- **Role-Based Access Control:** Different permissions for administrators and staff.
- **Patient Management:** Create, retrieve, update, soft-delete, and restore patient records.
- **Doctor Management:** Manage doctor information and records.
- **Appointment Management:** Create and manage appointments.
- **Branch Management:** Access branch-specific information.
- **Database Migrations:** Database schema management using Alembic.
- **Input Validation:** Request validation using Pydantic.
- **Pagination:** Paginated API responses.
- **Consistent Error Handling:** Standardized API error responses.
- **API Documentation:** Interactive Swagger UI and ReDoc documentation.
- **Automated Testing:** Tests covering tenant isolation, permissions, validation, and record management.
- **CareFlow Dashboard:** React-based frontend for interacting with the healthcare system.
- **Seven-Year Data Retention:** Soft deletion and record restoration support.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Backend programming |
| FastAPI | REST API framework |
| MySQL | Relational database |
| SQLAlchemy | Object-relational mapping |
| Alembic | Database migrations |
| JWT | Authentication |
| Argon2 | Password hashing |
| Pydantic | Request and data validation |
| Pytest | Automated testing |
| React | Frontend development |
| Vite | Frontend development server |
| JavaScript | Frontend programming |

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
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── style.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── migrations/
│   └── versions/
│
├── tests/
│   └── test_tenant_isolation.py
│
├── .gitignore
├── alembic.ini
├── requirements.txt
├── seed.py
├── DESIGN.md
├── openapi.json
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/adityanair2005/healthcare-multitenant-api.git
cd healthcare-multitenant-api
```

### 2. Create a Virtual Environment

The project uses Python 3.11.

```powershell
py -3.11 -m venv venv
```

### 3. Activate the Virtual Environment

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

### 4. Install Backend Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Create the MySQL Database

Open MySQL Command Line Client and execute:

```sql
CREATE DATABASE healthcare_db;
```

### 6. Configure Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@localhost:3306/healthcare_db
SECRET_KEY=YOUR_LONG_RANDOM_SECRET
```

Replace the database password and secret key with your own values.

**Important:** Never upload your `.env` file or expose database credentials and secret keys publicly.

### 7. Apply Database Migrations

Run:

```powershell
alembic upgrade head
```

This applies the database schema migrations.

### 8. Create Demo Branches and Users

Run:

```powershell
python seed.py
```

This initializes the demonstration data and user accounts.

### 9. Start the Backend API Server

Run:

```powershell
uvicorn app.main:app --reload --port 8010
```

The backend API will be available at:

`http://127.0.0.1:8010`

## API Documentation

Once the backend server is running, the API documentation is available at:

| Documentation | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8010/docs |
| ReDoc | http://127.0.0.1:8010/redoc |
| OpenAPI JSON | http://127.0.0.1:8010/openapi.json |

The repository also includes the exported `openapi.json` specification.

## Authentication

The API uses JWT Bearer authentication to protect authenticated endpoints.

**Login endpoint:**

`POST /auth/login`

### Demo Administrator Accounts

| Branch | Email | Password |
|---|---|---|
| Branch A | admin.a@healthcare.com | AdminA@123 |
| Branch B | admin.b@healthcare.com | AdminB@123 |

After logging in, use the returned access token through the Swagger UI **Authorize** option to access protected endpoints.

These credentials are intended for local demonstration and testing only. Replace them before production deployment.

## API Modules and Operations

| Module | Available Operations |
|---|---|
| Authentication | Login |
| Patients | Create, list, retrieve, update, soft-delete, restore |
| Doctors | Create, list, retrieve, update, soft-delete, restore |
| Appointments | Create, list, retrieve, update, soft-delete, restore |
| Branches | Retrieve own branch and branch details |
| Health | Root and health-check endpoints |

The API provides 23 endpoints across its modules.

## Multi-Tenant Data Isolation

The application follows a shared-database, multi-tenant architecture.

Each healthcare branch can access only the records associated with its own branch.

Tenant isolation is implemented through the following mechanisms:

- Patient, doctor, and appointment queries are restricted using the authenticated user's branch ID.
- The branch ID is obtained from the authenticated user rather than trusted from client input.
- Appointment creation validates that the selected patient and doctor belong to the same branch.
- Composite foreign keys help enforce branch-level data consistency.
- Access to records belonging to another branch is restricted.

Automated tests verify that one branch cannot access another branch's patients, doctors, appointments, or restricted branch information.

## Role-Based Access Control

The application supports two primary roles:

**Administrator (Admin)**

- Create records.
- View records.
- Update records.
- Soft-delete records.
- Restore deleted records.

**Staff**

- View permitted records.
- Cannot perform administrator-only create, update, delete, or restore operations.

Permissions are enforced through backend authorization checks.

## Data Retention and Soft Deletion

The application follows a minimum seven-year healthcare data-retention requirement.

The implementation uses soft deletion instead of physical deletion.

- Deleted records are marked using `deleted_at` and `deleted_by` metadata.
- Records are not physically removed through the application.
- Soft-deleted records remain stored.
- Administrators can restore records through the available restore functionality.
- Normal retrieval operations exclude soft-deleted records where applicable.
- Tenant isolation also applies to record access and restoration.

The current implementation does not include an application-level permanent deletion or purge operation. Records therefore remain stored beyond the required seven-year minimum.

Automated retention monitoring and archival scheduling are not currently implemented. These may be added as future production enhancements.

## Running Automated Tests

Activate the virtual environment and run:

```powershell
pytest -v
```

The automated test suite contains **14 tests**, covering:

- Branch-level tenant isolation.
- Prevention of unauthorized patient access.
- Prevention of unauthorized doctor access.
- Prevention of unauthorized appointment access.
- Branch-specific data visibility.
- Staff viewing permissions.
- Restrictions on staff administrative operations.
- Patient list pagination.
- Patient soft deletion.
- Patient restoration.
- Invalid patient age validation.
- Missing required field validation.

**Latest verified test result:**

```text
14 passed, 1 warning
```

## Frontend – CareFlow Dashboard

The project includes a React-based healthcare management dashboard called **CareFlow**.

The dashboard provides an interface for interacting with the healthcare API, including authentication and branch-specific patient management.

### Run the Backend

Open a PowerShell terminal in the project root:

```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8010
```

Backend API:

`http://127.0.0.1:8010`

Swagger documentation:

`http://127.0.0.1:8010/docs`

### Run the Frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend dashboard:

`http://localhost:5173/`

### Demo Login Credentials

| Branch | Email | Password |
|---|---|---|
| Branch A | admin.a@healthcare.com | AdminA@123 |
| Branch B | admin.b@healthcare.com | AdminB@123 |

Use the demonstration accounts to verify branch-specific access and dashboard functionality.

## Security Notes

The application includes the following security measures:

- Passwords are stored using secure password hashing.
- JWT tokens are used for authenticated API access.
- Branch-level access restrictions are enforced in backend queries.
- Role-based authorization protects administrative operations.
- Pydantic validates incoming request data.
- Environment variables are used for sensitive configuration.
- Appointment relationships are validated to prevent cross-branch references.

Production deployment should additionally use strong secret keys, HTTPS, secure credential management, database backups, and appropriate operational security controls.

## Project Status

The Healthcare Multi-Tenant REST API project includes:

- Multi-tenant database architecture.
- MySQL database integration.
- Alembic database migrations.
- JWT authentication.
- Role-based access control.
- Patient, doctor, and appointment management.
- Branch-level tenant isolation.
- Soft deletion and restoration.
- Request validation and pagination.
- Standardized error responses.
- Interactive API documentation.
- React-based CareFlow dashboard.
- Automated tests for core functionality.

**Automated test status: 14 passed.**

**Developed as a Healthcare Multi-Tenant REST API project.**
