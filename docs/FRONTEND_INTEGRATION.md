# Frontend Integration Guide for `Pramaan_frontend_final`

This guide explains how to connect your existing React + Vite frontend (`Pramaan_frontend_final`) to the `Pramaan_backend` API.

---

## 1. Configure Frontend Environment

Create or edit `.env` inside `Pramaan_frontend_final`:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

---

## 2. API Client Helper (`src/shared/api.js`)

Create a clean Axios or Fetch wrapper with automatic JWT token attachment and refresh:

```javascript
// src/shared/api.js
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('pramaan_access_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  if (options.body instanceof FormData) {
    delete headers['Content-Type']; // Let browser set multipart boundary
  }

  let response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  // Handle Token Expiry & Refresh
  if (response.status === 401 && localStorage.getItem('pramaan_refresh_token')) {
    const refreshRes = await fetch(`${API_BASE}/auth/token/refresh/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh: localStorage.getItem('pramaan_refresh_token') }),
    });

    if (refreshRes.ok) {
      const data = await refreshRes.json();
      localStorage.setItem('pramaan_access_token', data.access);
      headers['Authorization'] = `Bearer ${data.access}`;
      response = await fetch(`${API_BASE}${endpoint}`, { ...options, headers });
    } else {
      localStorage.removeItem('pramaan_access_token');
      localStorage.removeItem('pramaan_refresh_token');
      window.location.href = '/choose-portal';
    }
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.message || errorData.detail || 'API request failed');
  }

  return response.json();
}
```

---

## 3. Login Integration Example

In `src/citizen/screens/LoginScreen.jsx` or `src/enterprise/screens/auth/LoginScreen.jsx`:

```javascript
import { apiRequest } from '../../shared/api';

async function handleLogin(email, password) {
  try {
    const data = await apiRequest('/auth/login/', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    localStorage.setItem('pramaan_access_token', data.access);
    localStorage.setItem('pramaan_refresh_token', data.refresh);
    
    // Update React Context
    login(data.user);
    navigate('home');
  } catch (err) {
    alert(err.message || 'Login failed');
  }
}
```

---

## 4. Document Upload with File & Metadata

In `src/citizen/screens/UploadDocumentScreen.jsx`:

```javascript
import { apiRequest } from '../../shared/api';

async function uploadDocument(file, meta) {
  const formData = new FormData();
  formData.append('file', file);
  if (meta.docNumber) formData.append('document_number', meta.docNumber);
  if (meta.expiryDate) formData.append('expiry_date', meta.expiryDate);
  if (meta.issuer) formData.append('issuing_authority', meta.issuer);
  if (meta.notes) formData.append('notes', meta.notes);

  const result = await apiRequest('/documents/upload/', {
    method: 'POST',
    body: formData,
  });

  return result; // contains document ID and status="UPLOADED"
}
```

---

## 5. Polling for OCR Extraction Status

```javascript
async function pollDocumentStatus(documentId, onComplete) {
  const interval = setInterval(async () => {
    try {
      const doc = await apiRequest(`/documents/${documentId}/status/`);
      if (doc.status !== 'PROCESSING' && doc.status !== 'UPLOADED') {
        clearInterval(interval);
        onComplete(doc);
      }
    } catch (e) {
      clearInterval(interval);
    }
  }, 2000);
}
```

---

## 6. Add Missing Field

In `src/citizen/screens/DocumentAnalysisScreen.jsx`:

```javascript
async function handleAddMissingField(documentId, fieldName, fieldValue) {
  const newField = await apiRequest(`/documents/${documentId}/fields/add/`, {
    method: 'POST',
    body: JSON.stringify({
      field_name: fieldName,
      field_value: fieldValue,
    }),
  });
  return newField;
}
```

---

## 7. Connecting Xeno Chatbot

In `src/shared/XenoChatbot/XenoChatbot.jsx`:

```javascript
async function handleSendMessage(userMessage) {
  setMessages(prev => [...prev, { role: 'user', text: userMessage }]);
  try {
    const res = await apiRequest('/xeno/chat/', {
      method: 'POST',
      body: JSON.stringify({ message: userMessage }),
    });
    setMessages(prev => [...prev, { role: 'bot', text: res.message }]);
  } catch (err) {
    setMessages(prev => [...prev, { role: 'bot', text: "Sorry, I couldn't process your request." }]);
  }
}
```
