# TaskFlow – RESTful Task Management API

TaskFlow is a production-style RESTful Task Management API built with **Django** and **Django REST Framework (DRF)**. It enables registered users to securely manage their personal tasks using **JWT authentication** (with refresh-token rotation and blacklisting), strict ownership-based permissions, filtering, search, ordering, pagination, and interactive **Swagger / ReDoc** documentation.

---

## Features

- **User Authentication (JWT)**: Registration, login, token refresh, refresh-token blacklisting on logout, and authenticated profile retrieval.
- **Task CRUD Operations**: Full Create, Retrieve, Update (`PUT`), Partial Update (`PATCH`), and Delete (`DELETE`) operations.
- **Ownership & Security**: Strict per-user data isolation (`IsAuthenticated` + `IsTaskOwner`), read-only `user` binding to prevent user spoofing, and PBKDF2 password hashing.
- **Query Capabilities**: Filter by `status` (`Pending`, `In Progress`, `Completed`) and `priority` (`Low`, `Medium`, `High`), search by `title`, order by `created_at` (or `due_date`, `priority`, `status`), and paginate results (10 items per page).
- **Standardized Error Responses**: Consistent JSON error envelope with HTTP status codes and field-level validation details.
- **API Documentation**: Interactive OpenAPI 3.0 Swagger UI, ReDoc, and a ready-to-import Postman collection.
- **Django Admin**: Built-in admin panel for managing users, tasks, and blacklisted tokens.

---

## Technology Stack

- **Python** 3.14+
- **Django** 6.1.4
- **Django REST Framework** 3.18.3
- **Simple JWT** (`djangorestframework-simplejwt` 5.5.1)
- **drf-spectacular** 0.30.0 (Swagger / OpenAPI 3.0 / ReDoc)
- **django-filter** 26.2
- **python-dotenv** 1.2.4
- **django-cors-headers** 4.9.0
- **SQLite** (default database)

---

## Project Structure

```text
Restful Development/
├── accounts/                        # User registration, JWT auth, profile
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
├── config/                          # Project settings, root URLs, exception handler
│   ├── exceptions.py
│   ├── settings.py
│   └── urls.py
├── tasks/                           # Task model, CRUD viewset, filters, permissions
│   ├── admin.py
│   ├── filters.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
├── tests/                           # Automated API test suite
│   ├── test_auth.py
│   └── test_tasks.py
├── .env.example                     # Sample environment variables
├── .gitignore
├── manage.py
├── README.md
├── requirements.txt
└── TaskFlow.postman_collection.json # Postman collection with token scripts
```

---

## Installation & Setup (Windows PowerShell)

1. **Open PowerShell in the project directory:**

```powershell
cd "c:\Users\DELL\OneDrive\Desktop\Restful Development"
```

2. **Create and activate a virtual environment:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once, or invoke Python directly via `.\venv\Scripts\python.exe`.

3. **Install dependencies:**

```powershell
pip install -r requirements.txt
```

4. **Configure environment variables:**

Copy `.env.example` to `.env` and update `DJANGO_SECRET_KEY` for your environment:

```powershell
Copy-Item .env.example .env
```

5. **Run database migrations:**

```powershell
python manage.py makemigrations
python manage.py migrate
```

6. **(Optional) Create an admin superuser for Django Admin:**

```powershell
python manage.py createsuperuser
```

7. **Run the development server:**

```powershell
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

---

## API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Register a new user account | No |
| `POST` | `/api/auth/login/` | Obtain `access` and `refresh` JWT tokens | No |
| `POST` | `/api/auth/token/refresh/` | Refresh expired access token | No |
| `POST` | `/api/auth/logout/` | Blacklist refresh token to log out | Yes |
| `GET` | `/api/auth/profile/` | Retrieve authenticated user profile | Yes |

### Task CRUD Endpoints

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/tasks/` | Create a new task | Yes |
| `GET` | `/api/tasks/` | List authenticated user's tasks (paginated) | Yes |
| `GET` | `/api/tasks/{id}/` | Retrieve a specific task owned by user | Yes |
| `PUT` | `/api/tasks/{id}/` | Replace an entire task | Yes |
| `PATCH` | `/api/tasks/{id}/` | Partially update a task | Yes |
| `DELETE` | `/api/tasks/{id}/` | Delete a task | Yes |

### Filtering, Searching, Ordering & Pagination

- **Filter by status:** `GET /api/tasks/?status=Pending` (`Pending`, `In Progress`, `Completed`)
- **Filter by priority:** `GET /api/tasks/?priority=High` (`Low`, `Medium`, `High`)
- **Search by title:** `GET /api/tasks/?search=documentation`
- **Order by creation date:** `GET /api/tasks/?ordering=created_at` or `GET /api/tasks/?ordering=-created_at`
- **Pagination:** `GET /api/tasks/?page=2` (default page size: `10`)

---

## JWT Authentication Workflow

1. **Register** via `POST /api/auth/register/` with `username`, `email`, and `password`.
2. **Log in** via `POST /api/auth/login/` to receive `access` and `refresh` tokens.
3. **Authenticate requests** by including the header:
   ```text
   Authorization: Bearer <your_access_token>
   ```
4. **Refresh** an expired access token via `POST /api/auth/token/refresh/` with `{"refresh": "<your_refresh_token>"}`.
5. **Log out** via `POST /api/auth/logout/` with `{"refresh": "<your_refresh_token>"}` to blacklist the refresh token.

---

## API Documentation (Swagger & ReDoc)

Once the server is running:

- **Swagger UI:** `http://127.0.0.1:8000/api/docs/`
- **ReDoc:** `http://127.0.0.1:8000/api/redoc/`
- **OpenAPI Schema (JSON/YAML):** `http://127.0.0.1:8000/api/schema/`
- **Django Admin:** `http://127.0.0.1:8000/admin/`

In Swagger UI, click **Authorize**, enter `Bearer <your_access_token>` (or paste the token in the HTTP Bearer field), and test endpoints directly.

---

## Postman Testing Instructions

1. Open **Postman** and click **Import**.
2. Select `TaskFlow.postman_collection.json` from the project root.
3. Ensure the server is running (`python manage.py runserver`).
4. Run **Authentication -> Register** to create a user.
5. Run **Authentication -> Login** — a test script automatically stores `access_token` and `refresh_token` in the collection variables.
6. Run **Get Profile** or any **Tasks** endpoint (`Create Task`, `Get All Tasks`, `Get Single Task`, `Update Task (PUT)`, `Partial Update Task (PATCH)`, `Delete Task`). `Create Task` automatically saves `task_id` for subsequent single-task requests.

---

## Running Automated Tests

Run the full automated test suite using PowerShell:

```powershell
.\venv\Scripts\python.exe manage.py test -v 2
```
