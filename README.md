# python-skill-test

School Management System — skill-test solution.

A full-stack school-management app (React + Node/Express + PostgreSQL) plus a
standalone **Python microservice** that generates downloadable **PDF student
reports** by consuming the Node.js API.

## 🏗️ Architecture

```
skill-test/
├── frontend/         # React 18 + TypeScript + MUI (Vite)
├── backend/          # Node.js + Express + PostgreSQL (JWT + CSRF)
├── Python-service/   # FastAPI microservice for PDF reports  ← skill-test deliverable
├── seed_db/          # PostgreSQL schema (tables.sql) + seed data (seed-db.sql)
└── README.md
```

## 🎯 Skill-test deliverable — PDF report microservice

`Python-service/` exposes:

```
GET /api/v1/students/{id}/report   →   downloadable application/pdf
```

It authenticates to the Node.js backend, fetches a student from
`/api/v1/students/:id` (it **never** touches PostgreSQL directly), validates the
JSON with a Pydantic model, and renders the PDF with ReportLab.
Stack: **FastAPI · ReportLab · Pydantic · requests**. See
[`Python-service/README.md`](Python-service/README.md) for full details (auth flow,
CORS, Docker).

Supporting work on the existing app:
- Implemented the missing **student CRUD** controllers + Zod request validation (`backend/`).
- Fixed `addNewStudent` error masking and a `DATE → UTC` off-by-one in the report data.
- Added a **"Download PDF Report"** button to the student page and fixed the notice-form bug (`frontend/`).

## 🚀 Quick start

```bash
# 1) Database (PostgreSQL)
createdb school_mgmt
psql -d school_mgmt -f seed_db/tables.sql
psql -d school_mgmt -f seed_db/seed-db.sql

# 2) Backend  → http://localhost:5007
cd backend && npm install && cp .env.example .env && npm start

# 3) Python service  → http://localhost:8000  (docs at /docs)
cd Python-service && python -m venv .venv && .venv/Scripts/activate \
  && pip install -r requirements.txt && cp .env.example .env \
  && uvicorn app.main:app --port 8000

# 4) Frontend  → http://localhost:5173
cd frontend && npm install && npm run dev
```

**Demo credentials:** `admin@school-admin.com` / `3OU4zn3q6Zh9`

**Get a report:** open `http://localhost:8000/api/v1/students/<id>/report`, or in the
UI go to **Students → (a student) → Download PDF Report**.

## 📚 More docs
- [`backend/README.md`](backend/README.md) — API & backend setup
- [`frontend/README.md`](frontend/README.md) — frontend setup
- [`Python-service/README.md`](Python-service/README.md) — microservice details
- [`seed_db/README.md`](seed_db/README.md) — database schema

## 📄 License
MIT
