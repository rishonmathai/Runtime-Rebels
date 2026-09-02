# Production Deployment Guide

## Docker Compose Production Deployment
1. Set `DJANGO_DEBUG=False` and configure strong secret keys in `.env`.
2. Configure SSL / Reverse Proxy (Nginx / Caddy / Traefik) in front of port `8000`.
3. Start production containers:
```bash
docker-compose -f docker-compose.yml up -d --build
```
