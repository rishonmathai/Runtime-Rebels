# Redis & Celery Workflow Setup

Pramaan processes asynchronous tasks (PaddleOCR analysis, duplicate text comparison, periodic share link cleanups) using Celery and Redis.

## Broker URL
```env
REDIS_URL=redis://localhost:6379/0
```

## Running Celery Locally
In separate terminal windows:
```powershell
# Celery Worker
celery -A config worker --loglevel=info --pool=solo

# Celery Beat (Periodic Tasks)
celery -A config beat --loglevel=info
```
*(Note: On Windows, use `--pool=solo` or `--pool=threads` for local development).*
