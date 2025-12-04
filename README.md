# EV Charging System

A Django project for recording EV charging sessions, payments, and analytics. Includes a custom Lumina-style admin dashboard, reports, and station tracking.

## Features
- Charging sessions with MoMo or cash payments, kWh dispensed, station, vehicle, driver, and soft delete.
- Stations with status/uptime surfaced on the dashboard; only Owners/superusers can add stations.
- Custom admin dashboard: KPI cards (revenue, sessions, kWh), internal/external breakdown, charging activity chart (week/month/year), payment mix, station performance, leaderboard, and recent sessions.
- Mobile-friendly admin dashboard with app/model quick launcher.
- Soft delete/restore/hard delete actions with role-based permissions (Attendant cannot change/delete sessions).
- Reports (daily/monthly/yearly) templates ready for data wiring.

## Tech Stack
- Python 3.12, Django 5.2
- Chart.js for dashboard visuals
- Gunicorn + Whitenoise for production static serving

## Setup (uv)
1) Install deps from `uv.lock`:
```bash
uv sync
```

2) Run migrations:
```bash
uv run python manage.py migrate
```

3) Create a superuser:
```bash
uv run python manage.py createsuperuser
```

4) Run the server:
```bash
uv run python manage.py runserver
```

## Configuration
- Python version: 3.12 (`.python-version`)
- Static: `STATIC_URL=static/`, `STATIC_ROOT=staticfiles` (collect with `python manage.py collectstatic --noinput` for prod).
- Environment variables (set via `.env` / `python-decouple`):
  - `SECRET_KEY`
  - `DEBUG` (False in production)
  - `ALLOWED_HOSTS`

## Key Apps / Models
- `charging.ChargingSession`: vehicle, driver, station, start/end time, `kwh_dispensed`, `amount_paid`, `payment_method` (MOMO/CASH), soft delete.
- `charging.Station`: name, status (Active/Offline/Maintenance), location.
- `drivers.Driver` and `vehicles.Vehicle` (vehicles track `belongs_to_company` for internal/external splits).

## Admin Dashboard Notes
- Path: `/admin/` (custom site renders dashboard).
- KPIs/trends compare last 7 days vs previous 7.
- Charging Activity chart uses real session data; internal/external split comes from `vehicle.belongs_to_company`.
- Stations/top stations, payment breakdown, and recent sessions are driven by live data.
- Apps/Models launcher available on mobile.
- PWA-ready: manifest + service worker for installability/offline caching. Icons live in `static/icons/`; service worker caches core static assets.

## Roles and Permissions
- Owner/superuser: can add stations; can restore/hard-delete sessions.
- Manager: can soft delete sessions.
- Attendant: cannot change/delete sessions; station choice defaults to the user’s assigned station (if set), and the form is restricted to that station.

### Default users (bootstrap helper)
Run the bootstrap command to create sample users and groups:
```bash
uv run python manage.py bootstrap_ev_data
```
It sets up:
- owner / Owner123! (superuser, Owner group)
- manager / Manager123! (Manager group)
- attendant / Attendant123! (Attendant group)

## Reports
- Templates at `templates/reports/` (`daily.html`, `monthly.html`, `yearly.html`) are ready for data binding from your reporting views.

## Deployment
- Use Gunicorn (`gunicorn ev_charging.wsgi`) behind a reverse proxy.
- Enable Whitenoise for static files; run `collectstatic` during build.
- Set `DEBUG=False`, configure `ALLOWED_HOSTS`, and provide a strong `SECRET_KEY`.
