# Pramaan Backend

**Pramaan** is a production-ready, secure document-management, OCR extraction, verification, and workflow platform backend built with **Django REST Framework**, **FastAPI (PaddleOCR)**, **PostgreSQL**, **Redis + Celery**, and **MinIO**.

---

## 🏛️ Architecture Overview

```mermaid
graph TD
    Client["React Frontend (Pramaan_frontend_final)"] -->|REST API + JWT| Django["Django DRF Backend (:8000)"]
    Django -->|Relational Data & JSONB| Postgres[("PostgreSQL (:5432)")]
    Django -->|Async Tasks & Queues| Redis[("Redis (:6379)")]
    Redis --> Celery["Celery Workers & Beat"]
    Django -->|Private S3 Storage| MinIO[("MinIO (:9000/:9001)")]
    Celery -->|Internal OCR Pipeline| OCRService["FastAPI PaddleOCR Service (:8001)"]
    OCRService -->|Read Document| MinIO
    OCRService -->|Structured Data| Celery
    Celery -->|Save Results & Notifications| Postgres
```

---

## 🚀 Quick Start (Docker Compose — Recommended)

### 1. Configure Environment
Copy `.env.example` to `.env`:
```powershell
cp .env.example .env
```

### 2. Start All Services
```powershell
docker-compose up -d --build
```
This automatically boots:
- **Django Backend** at `http://localhost:8000`
- **FastAPI OCR Service** at `http://localhost:8001`
- **PostgreSQL Database** at `localhost:5432`
- **Redis Queue** at `localhost:6379`
- **MinIO Storage & Console** at `http://localhost:9000` / `http://localhost:9001`
- **Celery Worker & Scheduler**
- Runs migrations and seeds demo data automatically!

### 3. Access Swagger API Documentation
Open your browser to:
- **Swagger Interactive UI:** [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)
- **ReDoc UI:** [http://localhost:8000/api/redoc/](http://localhost:8000/api/redoc/)
- **FastAPI OCR Docs:** [http://localhost:8001/docs](http://localhost:8001/docs)

---

## 🔑 Pre-Seeded Demo Credentials

| Role | Email | Password | Features / Access |
|---|---|---|---|
| **Platform Admin** | `admin@pramaan.gov.in` | `admin123` | Global dashboard, HITL queue, user/enterprise management, audit logs |
| **Citizen** | `alex@example.com` | `citizen123` | Personal wallet, OCR review, missing field addition, document comparison |
| **Enterprise Admin** | `ananya@example.com` | `enterprise123` | Organization profile, member management, bulk upload |
| **Enterprise Verifier** | `rahul@example.com` | `enterprise123` | Document review queue, approve/reject verifications |
| **Enterprise Viewer** | `priya@example.com` | `enterprise123` | View organization verified document repository |

---

## 🔌 Connecting `Pramaan_frontend_final`

1. Open `Pramaan_frontend_final` folder.
2. In your `.env` file set:
   ```env
   VITE_API_BASE_URL=http://localhost:8000/api/v1
   ```
3. Run the frontend:
   ```powershell
   npm install
   npm run dev
   ```
4. Refer to `docs/FRONTEND_INTEGRATION.md` for complete code examples on connecting login, document uploads, OCR status polling, and the Xeno chatbot.

---

## 🧪 Running Automated Tests

```powershell
# Inside Docker container
docker-compose exec django python manage.py test

# Or locally (with active virtualenv)
python manage.py test tests
```

---

## 📁 Project Structure

```text
Pramaan_backend/
├── apps/
│   ├── accounts/          # Auth, JWT, user profiles, settings
│   ├── organizations/     # Enterprise management & memberships
│   ├── documents/         # Uploads, MinIO storage, OCR results, RapidFuzz comparison, share links
│   ├── verification/      # Review queue, HITL workflow, validation
│   ├── notifications/     # In-app notifications & reminders
│   ├── audit/             # Audit logs & CSV export
│   ├── dashboard/         # Citizen, enterprise, and admin metrics
│   ├── xeno/              # AI chatbot backend with rule-based/LLM providers
│   └── common/            # Base models, pagination, exceptions, permissions
├── config/                # Settings, URLs, Celery, WSGI/ASGI
├── ocr_service/           # FastAPI PaddleOCR microservice
├── scripts/               # DB wait, superuser creation, demo data seeding
├── tests/                 # Unit, API, and integration test suites
├── docs/                  # In-depth technical guides
├── postman/               # Postman v2.1 collection
├── docker-compose.yml     # Complete containerization
├── Dockerfile             # Django backend image
└── README.md
```
