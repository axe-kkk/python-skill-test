# Python Service — Student PDF Report Microservice

A standalone **FastAPI** microservice that generates downloadable **PDF reports** for
students. It does **not** touch PostgreSQL directly — it fetches student data from the
existing Node.js backend (`GET /api/v1/students/:id`), validates the response with a
**Pydantic** model, and renders a PDF with **ReportLab**. Configuration is loaded via
**pydantic-settings**.

```
GET /api/v1/students/{id}/report   ──▶   Python service
                                          │ 1. POST /api/v1/auth/login  (Node API)
                                          │ 2. GET  /api/v1/students/{id} (Node API)
                                          │ 3. Render PDF (ReportLab)
                                          ◀── application/pdf (attachment)
```

## Prerequisites

The PostgreSQL database **and** the Node.js backend must be running first, because this
service consumes the Node.js API:

1. Database is seeded (`seed_db/tables.sql`, `seed_db/seed-db.sql`).
2. Node.js backend is running on `http://localhost:5007` (`cd backend && npm start`).
   > The student CRUD endpoints (incl. `GET /students/:id`) must be implemented — they
   > are required for this service to return data.
3. Python 3.9+.

## Setup

```bash
cd Python-service

# (recommended) create a virtual environment
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env   # adjust values if your Node API runs elsewhere
```

### Configuration (`.env`)

| Variable           | Default                       | Description                                   |
|--------------------|-------------------------------|-----------------------------------------------|
| `NODE_API_URL`     | `http://localhost:5007`       | Base URL of the Node.js backend               |
| `NODE_API_PREFIX`  | `/api/v1`                     | API path prefix                               |
| `SERVICE_EMAIL`    | `admin@school-admin.com`      | Account used to authenticate against Node API |
| `SERVICE_PASSWORD` | `3OU4zn3q6Zh9`                | Password for that account                     |
| `REQUEST_TIMEOUT`  | `15`                          | Outbound HTTP timeout (seconds)               |
| `SERVICE_HOST`     | `0.0.0.0`                     | Bind host                                     |
| `SERVICE_PORT`     | `8000`                        | Bind port                                     |

## Run

```bash
# either
uvicorn app.main:app --reload --port 8000
# or
python -m app.main
```

- Service: <http://localhost:8000>
- Interactive docs (Swagger): <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

## Usage

```bash
# Download a student's PDF report (student id = 4, for example)
curl -L "http://localhost:8000/api/v1/students/4/report" -o student-4-report.pdf
```

Open the resulting `student-4-report.pdf` to verify its contents.

## How authentication works

The Node.js API protects `/students/:id` with two middlewares:

- **`authenticateToken`** — reads `accessToken` / `refreshToken` from cookies.
- **`csrfProtection`** — requires an `x-csrf-token` header that hashes to the
  `csrf_hmac` claim inside the access token.

So this service:

1. `POST /auth/login` with `{ "username", "password" }` → receives the `accessToken`,
   `refreshToken` and `csrfToken` cookies.
2. Replays those cookies (via a manual `Cookie` header) **plus** the `x-csrf-token`
   header on the `GET /students/:id` call.

> **Why a manual `Cookie` header?** The login cookies carry the `Secure` flag. Browsers
> send `Secure` cookies to `localhost` over plain HTTP, but Python's `requests` does
> not — it would silently drop them. Reading the cookie values and replaying them by
> hand avoids that without changing the backend. If the access token expires (15 min),
> the client re-logs in automatically on the next `401` and retries once.

## Endpoints

| Method | Path                              | Description                          |
|--------|-----------------------------------|--------------------------------------|
| `GET`  | `/api/v1/students/{id}/report`    | Generate & download the student PDF  |
| `GET`  | `/health`                         | Liveness / configuration check       |
| `GET`  | `/docs`                           | Swagger UI                           |

### Error handling

| Status | When                                                          |
|--------|---------------------------------------------------------------|
| `404`  | The Node.js API reports the student does not exist            |
| `502`  | Login failed or the Node.js API returned an unexpected status |
| `503`  | The Node.js API is unreachable (not running / wrong URL)      |

## Run with Docker

```bash
cd Python-service
docker build -t student-report-service .

# Reach the Node.js backend running on the host (Docker Desktop on Windows/macOS):
docker run --rm -p 8000:8000 \
  -e NODE_API_URL=http://host.docker.internal:5007 \
  student-report-service
```

> Inside a container `localhost` refers to the container itself, **not** your host —
> that's why `NODE_API_URL` must point at `host.docker.internal` (Docker Desktop) or a
> shared Docker network / compose service name. On plain Linux, run with
> `--add-host=host.docker.internal:host-gateway` or use `--network=host`.

Then download a report exactly as above:

```bash
curl -L "http://localhost:8000/api/v1/students/4/report" -o student-4-report.pdf
```

## Project layout

```
Python-service/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app + /students/{id}/report endpoint
│   ├── config.py        # pydantic-settings configuration
│   ├── node_client.py   # auth + data fetch from the Node.js API
│   ├── models.py        # Pydantic Student model (validates upstream JSON)
│   └── pdf_report.py    # ReportLab PDF rendering
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── .env.example
└── README.md
```
