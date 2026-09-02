# Pramaan Backend — API Reference

Base URL: `http://localhost:8000/api/v1`

Interactive Swagger UI: `http://localhost:8000/api/docs/`
ReDoc: `http://localhost:8000/api/redoc/`

---

## Authentication Header
Protected endpoints require a JWT Bearer token:
```http
Authorization: Bearer <access_token>
```

---

## 1. Authentication & Users (`/api/v1/auth/` & `/api/v1/users/`)

### Register Citizen
- **POST** `/auth/citizen/register/`
- **Request Body:**
```json
{
  "first_name": "Alex",
  "last_name": "Johnson",
  "email": "alex@example.com",
  "phone": "+91 9876543210",
  "password": "Password123!",
  "use_case": "student"
}
```
- **Response (201 Created):**
```json
{
  "user": {
    "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "email": "alex@example.com",
    "first_name": "Alex",
    "role": "citizen"
  },
  "tokens": {
    "access": "eyJhbGciOi...",
    "refresh": "eyJhbGciOi..."
  }
}
```

### Register Enterprise
- **POST** `/auth/enterprise/register/`
- **Request Body:**
```json
{
  "first_name": "Ananya",
  "last_name": "Shah",
  "email": "ananya@example.com",
  "organization_name": "Pramaan Demo Enterprise",
  "password": "Password123!"
}
```

### Login (All Roles)
- **POST** `/auth/login/`
- **Request Body:**
```json
{
  "email": "alex@example.com",
  "password": "Password123!"
}
```
- **Response (200 OK):**
```json
{
  "access": "eyJhbGciOi...",
  "refresh": "eyJhbGciOi...",
  "user": {
    "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "email": "alex@example.com",
    "name": "Alex Johnson",
    "role": "citizen"
  }
}
```

### Refresh Token
- **POST** `/auth/token/refresh/`
- **Request Body:** `{"refresh": "<refresh_token>"}`

### User Profile
- **GET / PUT** `/users/profile/`

### User Settings
- **GET / PUT** `/users/settings/`

---

## 2. Document Management (`/api/v1/documents/`)

### Upload Document
- **POST** `/documents/upload/`
- **Content-Type:** `multipart/form-data`
- **Form Fields:**
  - `file`: (binary PDF/JPG/PNG)
  - `document_type_id`: UUID (optional)
  - `document_number`: string (optional)
  - `expiry_date`: YYYY-MM-DD (optional)
  - `issuing_authority`: string (optional)
  - `notes`: string (optional)

### List Documents
- **GET** `/documents/?status=VERIFIED&search=Passport&page=1`

### Get Document Detail
- **GET** `/documents/<id>/`

### Polling Document Processing Status
- **GET** `/documents/<id>/status/`

### Add Missing Field (Manual)
- **POST** `/documents/<id>/fields/add/`
- **Request Body:**
```json
{
  "field_name": "Invoice Number",
  "field_value": "WMT-2026-00129"
}
```

### Edit OCR Field
- **PATCH** `/documents/<id>/fields/<field_id>/`
- **Request Body:**
```json
{
  "field_value": "Corrected Name"
}
```

### Compare Documents
- **POST** `/document-comparisons/`
- **Request Body:**
```json
{
  "document_ids": [
    "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "4fa85f64-5717-4562-b3fc-2c963f66afa7"
  ]
}
```

### Create Secure Share Link
- **POST** `/share-links/`
- **Request Body:**
```json
{
  "document_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "expires_in_hours": 48
}
```

---

## 3. Organizations (`/api/v1/organizations/`)
- **GET / PUT** `/organizations/` — Organization profile
- **GET / POST** `/organizations/members/` — Member list & invitations
- **DELETE** `/organizations/members/<id>/` — Remove member

---

## 4. Verification (`/api/v1/verification/`)
- **POST** `/verification/<doc_id>/action/`
```json
{
  "new_status": "VERIFIED",
  "comment": "All checks passed."
}
```
- **GET** `/verification/review-queue/` — Queue for verifiers

---

## 5. Xeno Chatbot (`/api/v1/xeno/`)
- **POST** `/xeno/chat/`
- **Request Body:** `{"message": "How do I compare documents?"}`
- **Response (200 OK):**
```json
{
  "assistant_name": "Xeno",
  "message": "To compare documents, navigate to the Compare tab, select 2 to 4 documents from your wallet, and click 'Compare'. RapidFuzz will automatically detect similarities and flag any conflicts!",
  "type": "help"
}
```

---

## 6. Dashboard & Health
- **GET** `/dashboard/citizen/` — Citizen metrics
- **GET** `/dashboard/enterprise/` — Enterprise overview & workflow health
- **GET** `/admin/dashboard/` — Platform KPIs
- **GET** `/health/` — System health check
