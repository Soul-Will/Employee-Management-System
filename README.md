# Employee Management System — Backend API & System Documentation

Welcome to the **Employee Management System (EMS) Backend** documentation. This application is a high-performance RESTful API service built with **FastAPI**, **SQLAlchemy 2.0 ORM**, **PostgreSQL**, **Alembic**, and **PyJWT**. It provides enterprise-grade management capabilities for administrators, departments, employees, file assets, and leave workflows.

---

## Table of Contents
1. [Architecture & System Flow](#architecture--system-flow)
2. [Database Schema & ER Models](#database-schema--er-models)
3. [Project Directory Structure](#project-directory-structure)
4. [Authentication & Authorization Flow](#authentication--authorization-flow)
5. [Business Workflows & Execution Flows](#business-workflows--execution-flows)
6. [API Summary & Metrics](#api-summary--metrics)
7. [Comprehensive API Reference](#comprehensive-api-reference)
   - [1. Admin Routers](#1-admin-routers)
   - [2. Department Routers](#2-department-routers)
   - [3. Employee Routers](#3-employee-routers)
8. [Data Validation & Business Rules](#data-validation--business-rules)
9. [Static Media & File Storage](#static-media--file-storage)
10. [Environment Setup & Installation](#environment-setup--installation)

---

## Architecture & System Flow

The application follows a clean modular architectural pattern with strict separation of concerns across 3 primary layers:

```
                  ┌───────────────────────────────┐
                  │      Client Requests          │
                  └──────────────┬────────────────┘
                                 │
                                 ▼
                  ┌───────────────────────────────┐
                  │   FastAPI Core & Middleware   │
                  │   (CORS, Static Files, Auth)  │
                  └──────────────┬────────────────┘
                                 │
            ┌────────────────────┼────────────────────┐
            ▼                    ▼                    ▼
   ┌─────────────────┐  ┌──────────────────┐  ┌─────────────────┐
   │  Admin Routers  │  │ Department Router│  │ Employee Router │
   └────────┬────────┘  └────────┬─────────┘  └────────┬────────┘
            │                    │                     │
            ▼                    ▼                     ▼
   ┌────────────────────────────────────────────────────────────┐
   │         Pydantic Validation & Utilities Layer              │
   │  (JWT Decode, Passlib Bcrypt, SMTPLib OTP, Regex Checkers) │
   └─────────────────────────────┬──────────────────────────────┘
                                 │
                                 ▼
   ┌────────────────────────────────────────────────────────────┐
   │            SQLAlchemy ORM & Database Layer                 │
   │        (SessionLocal Connection Pool & PostgreSQL)         │
   └────────────────────────────────────────────────────────────┘
```

---

## Database Schema & ER Models

The backend utilizes **7 core database tables** defined in SQLAlchemy:

```mermaid
erDiagram
    ADMIN ||--o{ DEPT : "manages"
    ADMIN ||--o{ EMPLOYEE : "registers"
    ADMIN ||--o{ LEAVE : "approves"
    DEPT ||--o{ EMPLOYEE_WORKSPACE : "contains"
    EMPLOYEE ||--|| EMPLOYEE_INFO : "has personal info"
    EMPLOYEE ||--|| EMPLOYEE_WORKSPACE : "has workspace details"
    EMPLOYEE ||--o{ LEAVE : "applies for"
    ADMIN ||--o{ OTP : "verifies with"
    EMPLOYEE ||--o{ OTP : "verifies with"

    ADMIN {
        string admin_id PK
        string name
        string email
        string password
        boolean isActive
        boolean isVerified
        boolean isDeleted
        datetime createdAt
        datetime modifiedAt
    }

    OTP {
        string otp_id PK
        string verification_id FK
        string email
        string otp
        datetime createdAt
        datetime modifiedAt
    }

    DEPT {
        string dept_id PK
        string admin_id FK
        string branch_no UK
        string dept_name
        string branch
        string branch_location
        datetime createdAt
        datetime modifiedAt
    }

    EMPLOYEE {
        string emp_id PK
        string admin_id FK
        string branch_no FK
        string emp_name
        string emp_desk_no
        string email
        string password
        boolean isActive
        boolean isVerified
        boolean isDeleted
        datetime createdAt
        datetime modifiedAt
    }

    EMPLOYEE_INFO {
        string id PK
        string emp_id FK
        string gender
        string age
        string address
        string city
        string state
        string contact_no
        string profile_picture
        string documents
        datetime createdAt
        datetime modifiedAt
    }

    EMPLOYEE_WORKSPACE {
        string id PK
        string emp_id FK
        string branch_no FK
        string dept_id FK
        datetime joining_date
        datetime hire_date
        string experience
        string salary
        string designation
        datetime createdAt
        datetime modifiedAt
    }

    LEAVE {
        string leave_id PK
        string emp_id FK
        string leave_type
        datetime start_date
        datetime end_date
        string reason
        string status
        string approved_by FK
        datetime createdAt
        datetime modifiedAt
    }
```

### Model Reference Links
- [`ADMIN`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/admin.py#L5): Stores superuser/administrator access records.
- [`OTP`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/admin.py#L17): Tracks temporary verification codes sent via email.
- [`DEPT`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/admin.py#L26): Manages company branches and department mappings.
- [`EMPLOYEE`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/employee.py#L6): Core authentication and identity table for staff.
- [`EMPLOYEE_INFO`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/employee.py#L21): Demographics, personal records, profile images, and identity documents.
- [`EMPLOYEE_WORKSPACE`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/employee.py#L36): Employment metadata (hire date, joining date, salary, designation, branch/dept).
- [`LEAVE`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/models/employee.py#L50): Tracks leave requests, start/end dates, reasons, and admin approval state.

---

## Project Directory Structure

```
Employee Management System/
│
├── main.py                   # FastAPI entrypoint, middleware, static mounts & router registrations
├── config.py                 # Loads environment variables via python-dotenv
├── alembic.ini               # Alembic database migration configuration
├── requirements.txt          # Third-party Python dependencies
│
├── alembic/                  # Database migration versions & env setup
│   └── versions/             # Auto-generated database migration scripts
│
├── database/
│   └── database.py           # SQLAlchemy Engine, Base & SessionLocal pool setup
│
├── logs/                     # Application logs generated by Loguru
│
├── static/                   # Static file uploads directory
│   ├── profile_pictures/     # Uploaded employee profile images
│   └── documents/            # Uploaded employee verification documents
│
└── src/
    ├── models/               # SQLAlchemy Database Model Definitions
    │   ├── admin.py          # ADMIN, OTP, and DEPT models
    │   └── employee.py       # EMPLOYEE, EMPLOYEE_INFO, EMPLOYEE_WORKSPACE, LEAVE models
    │
    ├── schema/               # Pydantic Schemas (Request/Response Models)
    │   ├── admin.py          # RegisterNewAdmin, SearchAdmin, PatchAdminDetails, etc.
    │   ├── department.py     # CreateNewDepartmentSchema, SearchDepartment, etc.
    │   └── employee.py       # RegisterNewEmployee, AddEmployeePersonalInfo, ApplyLeaveSchema, etc.
    │
    ├── routers/              # API Endpoint Controllers (Handlers)
    │   ├── admin.py          # Admin auth, dashboard metrics, leave approvals, search/patch/delete
    │   ├── department.py     # Department CRUD and department employee listing
    │   └── employee.py       # Employee auth, OTP verification, personal/workspace info, uploads, leaves
    │
    └── utils/                # Helper utilities & validation engines
        ├── admin.py          # Password hashing, JWT token generation/verification, SMTP email OTP
        ├── department.py     # Branch/Department uniqueness and existence validators
        └── employee.py       # Date formats, phone, desk booking, experience, salary & leave checkers
```

---

## Authentication & Authorization Flow

The API enforces Security & Authentication using **JSON Web Tokens (JWT)** with `HS256` signature algorithm.

### 1. Admin Verification & Token Issuance
```
[POST /register_new_admin]
        │ (Creates unverified Admin: isVerified=False)
        ▼
[POST /generate_otp] ──> Sends 6-digit numeric OTP via SMTP (Gmail)
        │
        ▼
[DELETE /verify_otp] ──> Validates OTP, deletes OTP entry, sets isVerified=True
        │
        ▼
[GET /login] ─────────> Validates passlib bcrypt hash ──> Issues JWT Token (role="admin", 30-day exp)
```

### 2. Header Authorization Requirement
Protected routes inspect incoming headers using the helper [`verify_token`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/admin.py#L110) or [`verify_employee_token`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L86):

```http
token: <your_jwt_access_token>
```

---

## Business Workflows & Execution Flows

### Employee Onboarding Flow
1. **Admin Registration**: Admin invokes `POST /register_new_employee` to generate an employee identity tied to a specific branch and desk number.
2. **Email Verification**: Admin requests OTP via `POST /generate_otp_to_verfiy_employee_email` and submits code to `GET /verify_otp_for_email_employee`.
3. **Password Configuration**: Employee initializes password via `PUT /forget_password_set_new_password` after requesting reset OTP.
4. **Personal Information Hydration**: Admin/Employee populates personal metrics via `POST /add_employee_info` (Gender, Age, Phone, Address).
5. **Workspace Metadata Hydration**: Admin sets employment details via `POST /add_employee_workspace_details` (Hire Date, Joining Date, Salary, Designation).
6. **Document Uploads**: Employee uploads profile image via `POST /upload_profile_picture` and credentials via `POST /upload_documents`.

### Leave Application & Approval Workflow
1. **Submit Application**: Employee invokes `POST /apply_leave` specifying `leave_type`, `start_date`, `end_date`, and `reason`. The initial state is created as `PENDING`.
2. **Review Leaves**: Admin views all pending/historical requests via `GET /admin/all_leaves`.
3. **Decision & Action**: Admin submits `PATCH /admin/approve_leave/{leave_id}` with `APPROVED` or `REJECTED`. The system updates the status and records `approved_by` with the Admin ID.

---

## API Summary & Metrics

- **Total API Routers**: `3` Modules ([`admin_routers`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L12), [`department_api`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L10), [`employee_api`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L23))
- **Total API Route Handlers / Bindings**: **`37` Endpoints**
  - **Admin Module**: `14` Handlers (including dashboard stats, leave approvals, auth, admin search/update)
  - **Department Module**: `6` Handlers (Department CRUD & department staff search)
  - **Employee Module**: `17` Handlers (Auth, OTP, personal info, workspace details, file uploads, leave management)
- **Authentication Strategy**: JWT Bearer Tokens in `token` HTTP Header
- **Pagination Standard**: Default Page `1`, Limit `10` (max limit `100`), with standard envelope: `total`, `page`, `limit`, `total_pages`, `data`

---

## Comprehensive API Reference

### 1. Admin Routers
*Source Code: [`src/routers/admin.py`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py)*

| Method | Path / Endpoint | Function / Link | Auth Required | Description | Request Body / Params | Response |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/register_new_admin` | [`register_new_admin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L15) | None | Registers a new admin user (requires verification). | [`RegisterNewAdmin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/admin.py#L4) | `"Registration Successful"` |
| `POST` | `/generate_otp` | [`generatee_otp`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L34) | None | Sends a 6-digit OTP to admin email for verification. | Query: `email: str` | `"OTP Generated Successfully"` |
| `DELETE` | `/verify_otp` | [`verify_otp`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L58) | None | Verifies OTP code and activates admin account (`isVerified=True`). | Query: `email: str, otp: str` | `"Email Verification Done Successfully"` |
| `GET` | `/login` | [`login`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L72) | None | Authenticates verified admin and returns a 30-day JWT. | Query: `name: str, password: str` | `{"Access Token": "<token>"}` |
| `GET` | `/admin/dashboard_stats`<br>`/dashboard_stats` | [`dashboard_stats`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L85) | Admin (`token`) | Returns high-level dashboard analytics (total admins, depts, active/inactive staff, new hires). | Header: `token: str` | [`DashboardStatsSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/admin.py#L23) |
| `GET` | `/search_all_admin` | [`search_all_admin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L109) | Admin (`token`) | Returns paginated list of active admins with search and sorting. | Query: `page, limit, search, sort_by, sort_order`<br>Header: `token: str` | Paginated JSON payload |
| `GET` | `/search_admin` | [`search_admin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L150) | Admin (`token`) | Fetches full admin object details by admin ID. | Query: `search_id: str`<br>Header: `token: str` | [`SearchAdmin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/admin.py#L9) |
| `PATCH` | `/update_admin` | [`update_admin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L158) | Admin (`token`) | Modifies logged-in admin's profile (name, email, password). Resets verification if email changes. | Body: [`PatchAdminDetails`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/admin.py#L14)<br>Header: `token: str` | Update confirmation & updated object |
| `GET` | `/delete_admin` | [`delete_admin`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L181) | Admin (`token`) | Performs a soft-delete on the authenticated admin account. | Header: `token: str` | `"Admin Data Deleted"` |
| `POST` | `/forget_password_and_generate_otp` | [`forget_password_and_generate_otp`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L195) | None | Generates reset OTP for an admin forgotten password. | Query: `email: str` | `"OTP Generated Successfully For Forget Password"` |
| `PUT` | `/forget_password_set_new_password` | [`forget_password_set_new_password`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L224) | OTP Verified | Overwrites forgotten admin password after validating OTP. | Body: [`ForgetAdminPassword`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/admin.py#L19)<br>Query: `email: str, otp: str` | `"Password Changed Successfully"` |
| `GET` | `/reset_password` | [`reset_password`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L236) | Admin (`token`) | Authenticated route for logged-in admin password change. | Body: [`ForgetAdminPassword`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/admin.py#L19)<br>Header: `token: str` | `"Password Changed Successfully"` |
| `GET` | `/admin/all_leaves`<br>`/all_leaves` | [`all_leaves`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L251) | Admin (`token`) | Paginated list of employee leaves with status filtering (`APPROVED`, `REJECTED`, `PENDING`). | Query: `page, limit, status`<br>Header: `token: str` | Paginated leave records |
| `PATCH` | `/admin/approve_leave/{leave_id}`<br>`/approve_leave/{leave_id}` | [`approve_leave`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/admin.py#L290) | Admin (`token`) | Updates employee leave status (`APPROVED`, `REJECTED`, `PENDING`) and records approver ID. | Path: `leave_id: str`<br>Body: [`ApproveLeaveSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L108)<br>Header: `token: str` | Updated leave status response |

---

### 2. Department Routers
*Source Code: [`src/routers/department.py`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py)*

| Method | Path / Endpoint | Function / Link | Auth Required | Description | Request Body / Params | Response |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/create_new_department` | [`create_new_department`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L12) | Admin (`token`) | Adds a new department and assigns branch metadata. | Body: [`CreateNewDepartmentSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/department.py#L4)<br>Header: `token: str` | `"New Department Added Successfully"` |
| `GET` | `/search_all_department` | [`search_all_department`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L37) | Admin (`token`) | Fetches full list of company departments. | Header: `token: str` | List of [`SearchDepartment`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/department.py#L10) |
| `GET` | `/search_department` | [`search_department`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L45) | Admin (`token`) | Searches department by department unique ID. | Query: `search_id: str`<br>Header: `token: str` | List matching [`SearchDepartment`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/department.py#L10) |
| `PATCH` | `/update_department` | [`update_department`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L53) | Admin (`token`) | Updates branch number, department name, branch name, or location. | Query: `branch_no: str`<br>Body: [`PatchDepartmentSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/department.py#L18)<br>Header: `token: str` | Updated department details |
| `DELETE` | `/delete_department` | [`delete_department`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L82) | Admin (`token`) | Deletes a branch department record from the system database. | Query: `branch_no: str`<br>Header: `token: str` | `"Branch Deleted Successfully"` |
| `GET` | `/department/{id}/employees` | [`get_department_employees`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/department.py#L100) | Admin or Employee | Returns paginated list of active employees assigned to a given department or branch ID. | Path: `id: str`<br>Query: `page, limit, search`<br>Header: `token: str` | Department info & employee array |

---

### 3. Employee Routers
*Source Code: [`src/routers/employee.py`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py)*

| Method | Path / Endpoint | Function / Link | Auth Required | Description | Request Body / Params | Response |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `POST` | `/register_new_employee` | [`register_new_employee`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L27) | Admin (`token`) | Registers employee profile, branch, desk number, and optional password. | Body: [`RegisterNewEmployee`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L5)<br>Header: `token: str` | `"Employee Register Successfully"` |
| `POST` | `/login` | [`employee_login`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L56) | None | Employee authentication endpoint. Returns 30-day JWT (`role="employee"`). | Body: [`EmployeeLoginSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L12) | `{"Access Token": "<token>"}` |
| `GET` | `/logout` | [`employee_logout`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L69) | Employee (`token`) | Logs out active employee session. | Header: `token: str` | `{"Message": "Employee Logout Successful"}` |
| `POST` | `/forget_password_and_generate_otp` | [`employee_forget_password_and_generate_otp`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L74) | None | Sends OTP to employee email for forgotten password recovery. | Query: `email: str` | `"OTP Generated Successfully..."` |
| `PUT` | `/forget_password_set_new_password` | [`employee_forget_password_set_new_password`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L103) | OTP Verified | Overwrites forgotten employee password after validating OTP. | Body: [`EmployeeForgetPasswordSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L16)<br>Query: `email: str, otp: str` | `"Password Changed Successfully"` |
| `POST` | `/generate_otp_to_verfiy_employee_email` | [`generate_otp_to_verfiy_employee_email`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L117) | Admin (`token`) | Admin triggers email verification OTP send to employee. | Query: `email: str`<br>Header: `token: str` | `"OTP Generated Successfully"` |
| `GET` | `/verify_otp_for_email_employee` | [`verify_otp_for_email_employee`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L144) | Admin (`token`) | Verifies OTP sent to employee email and sets `isVerified=True`. | Query: `email: str, otp: str`<br>Header: `token: str` | `"Email Verification Done Successfully"` |
| `POST` | `/add_employee_info` | [`add_employee_info`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L162) | Admin (`token`) | Saves demographic details (gender, age, address, city, state, contact). | Query: `emp_id: str`<br>Body: [`AddEmployeePersonalInfo`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L20)<br>Header: `token: str` | Success message & data object |
| `POST` | `/add_employee_workspace_details` | [`add_employee_workspace_details`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L192) | Admin (`token`) | Sets branch, hire date, joining date, experience, salary, designation. | Body: [`AddEmployeeWorkspaceInfo`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L28)<br>Header: `token: str` | Success message & workspace data |
| `POST` | `/upload_profile_picture` | [`upload_profile_picture`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L234) | Employee (`token`) | Uploads employee profile image (`UploadFile`) to disk static storage. | Form File: `file`<br>Header: `token: str` | `{"profile_picture": "/static/profile_pictures/..."}` |
| `POST` | `/upload_documents` | [`upload_documents`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L255) | Employee (`token`) | Uploads identity or resume document (`UploadFile`) to disk storage. | Form File: `file`<br>Header: `token: str` | `{"document": "/static/documents/..."}` |
| `GET` | `/display_all_employee_data` | [`display_all_employee_data`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L278) | Admin or Employee | Returns paginated list of staff joined across `EMPLOYEE`, `INFO`, and `WORKSPACE` tables with filtering & search. | Query: `page, limit, search, department_id, sort_by, sort_order`<br>Header: `token: str` | Paginated joined employee list |
| `GET` | `/display_specific_employee_data` | [`display_specific_employee_data`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L358) | Admin or Employee | Retrieves full consolidated profile for a single employee ID. | Query: `emp_id: str`<br>Header: `token: str` | Consolidated [`DisplayEmployeeData`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L52) |
| `PATCH` | `/update_employee_data` | [`update_employee_data`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L396) | Admin (`token`) | Updates any combination of personal or workspace fields for an employee. | Query: `emp_id: str`<br>Body: [`PatchEmployeeDataSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L73)<br>Header: `token: str` | Update confirmation message |
| `DELETE` | `/delete_employee_data` | [`delete_employee_data`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L477) | Admin (`token`) | Soft-deletes employee (`isDeleted=True`) and removes personal/workspace records. | Query: `emp_id: str`<br>Header: `token: str` | `"Employee Data Deleted"` |
| `POST` | `/apply_leave` | [`apply_leave`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L505) | Employee (`token`) | Submits a new leave request (`leave_type`, `start_date`, `end_date`, `reason`). | Body: [`ApplyLeaveSchema`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/schema/employee.py#L91)<br>Header: `token: str` | Created leave details (`status: PENDING`) |
| `GET` | `/my_leaves` | [`my_leaves`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/routers/employee.py#L532) | Employee (`token`) | Fetches all past and pending leave requests submitted by current employee. | Header: `token: str` | Array of leave application objects |

---

## Data Validation & Business Rules

The backend enforces robust data validation across utility helpers:

1. **Admin Credentials** ([`src/utils/admin.py`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/admin.py#L32)):
   - **Username Criteria**: Minimum 8 characters, alphanumeric + `_` or `-`.
   - **Password Criteria**: Minimum 8 characters, requiring at least one uppercase letter, one lowercase letter, one digit, and one special character (`@#$%^&+=`).
2. **Desk Allocation** ([`check_employee_desk_number`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L20)):
   - Prevents duplicate desk assignment if occupied by an active, verified employee.
3. **Gender Validation** ([`check_gender`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L38)):
   - Accepts strictly `"MALE"` or `"FEMALE"`.
4. **Phone Format** ([`check_phone_pattern`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L48)):
   - Requires exactly 10 numeric digits.
5. **Employment Date Logic** ([`check_hire_date`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L54), [`check_joining_date`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L63)):
   - Dates must follow `YYYY-MM-DD` format.
   - Future hire dates are prohibited.
   - Joining date cannot precede the hire date.
6. **Leave Dates Logic** ([`check_leave_dates`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/src/utils/employee.py#L96)):
   - `start_date` cannot be later than `end_date`.

---

## Static Media & File Storage

Static media files are mounted via FastAPI's `StaticFiles` in [`main.py`](file:///d:/Classes/Python/FAST%20API/Projects/Employee%20Mangament%20System/main.py#L26) at `/static`:

- **Profile Pictures**: Saved to `./static/profile_pictures/{uuid}_{filename}`
- **Verification Documents**: Saved to `./static/documents/{uuid}_{filename}`
- **Public URL Access**: `http://localhost:8000/static/profile_pictures/<filename>`

---

## Environment Setup & Installation

### 1. Prerequisites
- Python 3.10+
- PostgreSQL database instance

### 2. Environment Configuration (`.env`)
Create a `.env` file in the project root:
```env
DB_URL=postgresql://postgres:your_password@localhost:5432/employee_management_db
SENDER_MAIL=your_gmail_address@gmail.com
PASSWORD=your_gmail_app_password
SEC_KEY=your_super_secret_jwt_key
ALGO=HS256
```

### 3. Installation Steps
```bash
# 1. Clone & navigate to project root
cd "Employee Mangament System"

# 2. Create and activate Python virtual environment
python -m venv env
env\Scripts\activate

# 3. Install required packages
pip install -r requirements.txt

# 4. Run Alembic database migrations
alembic upgrade head

# 5. Start the Uvicorn development server
uvicorn main:app --reload
```

### 4. Interactive OpenAPI Docs
Once the server is running, explore and test the endpoints interactively:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc UI**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
