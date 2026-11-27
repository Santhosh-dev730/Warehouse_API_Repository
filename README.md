# Warehouse Management System — Backend API

Django + Django REST Framework API for the 5×5 Warehouse Management System.

## Supported Runtime
- Python 3.11+ (tested on Python 3.14)
- SQLite for local evaluation (`SQLITE_PATH` supported)

## Local Setup

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate --noinput
```

### Seeding Demo Data
Set the evaluation/demo user credentials in your shell (do not commit real passwords):

```bash
# Example (PowerShell):
$env:EVAL_ADMIN_USERNAME="demo_admin"
$env:EVAL_ADMIN_PASSWORD="<disposable-password>"
$env:EVAL_AUDITOR_USERNAME="demo_auditor"
$env:EVAL_AUDITOR_PASSWORD="<disposable-password>"
$env:EVAL_TECHNICIAN_USERNAME="demo_technician"
$env:EVAL_TECHNICIAN_PASSWORD="<disposable-password>"

python manage.py seed_demo
```

### Running the Server
```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

## API Endpoints
- `GET /health/` — Unauthenticated health check (`{"status": "ok"}`)
- `POST /api/auth/login/` — Login and receive JWT tokens + user role
- `GET /api/auth/me/` — Current authenticated user info
- `GET /api/users/`, `POST /api/users/`, `PATCH/DELETE /api/users/<id>/` — User management (Admin only)
- `GET /api/warehouse/map/` — 5×5 grid locations + pallet info + summary counts
- `GET /api/warehouse/locations/<code>/` — Single location & pallet details
- `GET /api/warehouse/shuttle/` — Shuttle status & battery percentage
- `POST /api/pallets/load/` — Load pallet via A1 to a free storage location (Technician/Admin)
- `POST /api/pallets/unload/` — Unload pallet from a storage location via A1 (Technician/Admin)
- `GET /api/dashboard/` — Current counts, 7-day occupancy history, and stored pallets (Auditor/Admin)
