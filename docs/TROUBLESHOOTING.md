# Troubleshooting & FAQ

### 1. `pg_isready` connection error
- Ensure PostgreSQL container is running: `docker-compose ps`
- Verify DB port `5432` is not occupied by a local PostgreSQL service.

### 2. Celery tasks not executing on Windows
- Windows multiprocessing requires `--pool=solo` when running Celery outside Docker:
  `celery -A config worker -l info -P solo`

### 3. MinIO presigned URL signature mismatch
- In Docker environments, ensure `MINIO_ENDPOINT` in frontend client resolves to `localhost:9000` while internal Django uses `minio:9000`.

### 4. PaddleOCR installation issues on Windows
- If running OCR service without Docker on Windows, ensure Microsoft Visual C++ Redistributable is installed.
