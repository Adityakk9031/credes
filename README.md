# Task Management API

A robust Django REST Framework (DRF) API for a minimal Task Management System with Role-Based Access Control (RBAC), JWT authentication, and soft-delete capabilities.

## Features

- **Custom User Model**: Email-based authentication (no username).
- **Authentication**: Secure JWT-based login and token refresh.
- **RBAC (Role-Based Access Control)**:
  - **Admin**: Full control (create/delete tasks, view all, manage users).
  - **User**: Manage assigned tasks (view, update status, add comments).
- **Soft Delete**: Deactivating users without losing data integrity (tasks and comments preserved).
- **Task Management**: Status transitions (To-Do, In-Progress, Done).
- **Comments**: Discussion layer on tasks.
- **API Documentation**: Auto-generated Swagger/OpenAPI schema.
- **Filtering & Search**: Search by title/description; filter by status or assignee.

## Tech Stack

- **Framework**: Django 4.2+, DRF 3.15+
- **Auth**: SimpleJWT
- **Database**: SQLite (default for easy setup)
- **Docs**: drf-spectacular (Swagger UI)
- **Testing**: pytest-django

## Setup & Local Run

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Migrations**:
   ```bash
   python manage.py makemigrations api
   python manage.py migrate
   ```

3. **Create a Superuser (Admin)**:
   ```bash
   python manage.py createsuperuser
   ```

4. **Start Dev Server**:
   ```bash
   python manage.py runserver
   ```

5. **Access API Docs**:
   Visit `http://127.0.0.1:8000/api/docs/` for interactive Swagger documentation.

## Auth Flow (JWT)

1. **Register**: `POST /auth/register/`
2. **Login**: `POST /auth/login/` (returns `access` and `refresh` tokens).
3. **Authorized Requests**: Include `Authorization: Bearer <access_token>` header.
4. **Refresh**: `POST /auth/token/refresh/` to get a new access token.

## Key Endpoints

| Endpoint | Method | Role | Description |
|---|---|---|---|
| `/auth/register/` | `POST` | Public | Register a new user |
| `/auth/login/` | `POST` | Public | Obtain JWT tokens |
| `/api/v1/users/` | `GET` | Admin | List all users |
| `/api/v1/users/{id}/soft-delete/` | `PATCH` | Admin | Soft delete a user |
| `/api/v1/tasks/` | `GET/POST` | Both/Admin | List tasks / Create task |
| `/api/v1/tasks/{id}/status/` | `PATCH` | User (Assignee) | Update task status |
| `/api/v1/tasks/{id}/comments/` | `POST` | User (Assignee) | Add comment to task |

## Soft Delete Approach

When an admin soft-deletes a user, `is_active` is set to `False`. 
- **Auth**: SimpleJWT automatically rejects tokens for inactive users.
- **Integrity**: Foreign keys are set to `PROTECT`, meaning related tasks and comments stay in the database even after the author is "deleted".
- **UX**: The Task serializer includes `assigned_to_inactive: true` to help frontends clarify the status.

## Testing

Run tests using pytest:
```bash
pytest
```
Tests cover registration, RBAC task creation, status updates, and comment visibility.
