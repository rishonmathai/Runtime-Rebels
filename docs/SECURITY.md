# Security & RBAC Architecture

Pramaan implements enterprise-grade security protocols:

1. **Authentication:**
   - JWT tokens (SimpleJWT) with access token (30 mins) and refresh token rotation (7 days).
   - Token blacklisting upon logout.

2. **Role-Based Access Control (RBAC):**
   - **Citizen:** Can only query and manage personal documents, profile, and settings.
   - **Enterprise Admin/Verifier:** Can manage organization repository and review queue.
   - **Enterprise Viewer:** Read-only access to organization verified assets.
   - **Platform Admin:** Platform-wide oversight, HITL queue, and audit logs.

3. **Storage Security:**
   - MinIO private storage.
   - Time-limited expiring Presigned URLs for downloads.
   - Token-gated revocable document sharing links.
