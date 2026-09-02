# Database Setup Guide

Pramaan uses **PostgreSQL 15+** with UUID primary keys and JSONB fields for dynamic extracted document attributes.

## Local PostgreSQL Setup (Without Docker)

1. **Install PostgreSQL** and start the service:
```bash
# On Windows (PostgreSQL installer or Chocolatey)
choco install postgresql
```

2. **Create Database and User:**
```sql
CREATE USER pramaan_user WITH PASSWORD 'pramaan_dev_password';
CREATE DATABASE pramaan_db OWNER pramaan_user;
GRANT ALL PRIVILEGES ON DATABASE pramaan_db TO pramaan_user;
```

3. **Run Migrations:**
```powershell
python manage.py makemigrations accounts organizations documents verification notifications audit dashboard xeno
python manage.py migrate
```

4. **Seed Initial Demo Data:**
```powershell
python manage.py seed_demo_data
```
