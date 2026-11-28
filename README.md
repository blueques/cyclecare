# CycleCare

CycleCare is a Django period and wellness tracker backed by SQLite.

## Project layout

- `cyclecare/` contains Django project settings, URL routing, and the WSGI entry point.
- `tracker/` contains the Django app, database models and migrations, templates, static assets, and tests.

## Run locally (Windows PowerShell)

From the repository root:

```powershell
cd tracker
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

Open <http://127.0.0.1:8000/>. The tracker, conditions, and nutrition pages are available at `/tracker/`, `/endometriosis/`, and `/nutrition/`.

The SQLite database and virtual environment are local-only and excluded from Git. For deployment, configure `DJANGO_SECRET_KEY` and set `DJANGO_DEBUG=0`.
