# MinIO S3 Storage Setup

Pramaan utilizes **MinIO** as an S3-compatible private document storage layer.

## MinIO Configuration
In `.env`:
```env
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=pramaan_minio
MINIO_SECRET_KEY=pramaan_minio_secret
MINIO_BUCKET=pramaan-documents
MINIO_SECURE=False
```

## MinIO Console
- Web Console URL: `http://localhost:9001`
- Credentials: User `pramaan_minio`, Password `pramaan_minio_secret`

## Automatic Bucket Creation
Docker Compose includes `minio_init` which automatically creates the `pramaan-documents` bucket and sets up access policies on first boot.
