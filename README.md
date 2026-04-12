# Lost and Found System (Vue + Django)

This project implements the required features from the specification:
- User registration/login/logout with cookie-based login persistence
- Create notice (`lost` / `found`) with image upload
- List all active notices with `respond` and `view`
- List "My Notices" (created by me / responded by me)
- Respond to a notice (message textbox)
- Notice detail page with full response history
- Mark notice as completed

## Tech Stack

- Frontend: Vue 3 + Vue Router + Axios + Vite
- Backend: Django 4.2
- Database: SQLite by default (MySQL configurable via environment variables)

## Project Structure

```
.
backend/
  api/
  config/
  manage.py
  requirements.txt
frontend/
  src/
  package.json
scripts/
  setup.mjs
  dev-runner.mjs
README.md
```

## Quick Start (Recommended)

Run from the project root:

```bash
npm run setup
npm run dev
```

`npm run setup` does:
- install backend Python dependencies
- apply Django migrations
- install frontend dependencies

`npm run dev` does:
- apply migrations automatically
- start Django on `127.0.0.1:8000`
- start Vue/Vite on `127.0.0.1:5173`

Use `Ctrl + C` once to stop both.

## Backend Setup

1. Create a virtual environment and install dependencies:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Run migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

3. Start backend server:

```bash
python manage.py runserver 127.0.0.1:8000
```

## Frontend Setup

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Start frontend:

```bash
npm run dev
```

Frontend runs on `http://127.0.0.1:5173` and proxies `/api` to Django.

## Key API Endpoints

- `GET /api/csrf/`
- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/me/`
- `GET /api/notices/`
- `POST /api/notices/`
- `GET /api/notices/<id>/`
- `POST /api/notices/<id>/respond/`
- `POST /api/notices/<id>/complete/`
- `GET /api/my-notices/`

## Notes

- The `respond` endpoint automatically marks the notice as completed to follow the given specification.
- For MySQL, set environment variables from `backend/.env.example` and install a MySQL driver.
