# CycleCare (Django + Python + SQLite Companion Project)

This directory contains the Python/Django + SQLite + vanilla JavaScript/CSS implementation of CycleCare.

## Local Setup
From the repository root, enter this directory with `cd tracker`. If your terminal is already in this directory, skip that step.

The local development settings use a fixed development-only secret key so sessions survive server restarts. For deployment, set `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=0`.

The app pages are available at `/tracker/`, `/endometriosis/`, and `/nutrition/`.

### Windows (PowerShell)
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```
