# StudyWise

StudyWise is an adaptive study planner for university students. A student adds their courses, exam dates, deadlines and topics, rates how ready they feel, and StudyWise ranks the topics by what needs attention first, explains every ranking, and builds a day-by-day study plan around the hours they have.

This repository holds the FYP-I build: a React web app, a Flask API and a PostgreSQL database.

## Features

- **Accounts**: sign up with an emailed 6-digit code, sign in, sign out, forgot and reset password, and an editable profile.
- **Courses and topics**: courses with exam date, credit hours, description and deadlines; topics with importance, confidence and readiness, in an order the student sets. Program, course and topic suggestions come from a built-in catalog.
- **Explainable priorities**: every topic is grouped as Study first, Study soon or Can wait, with one to three plain reasons such as "Exam in 5 days". The score behind it stays on the server and in the API.
- **Study plan**: weekly study hours become stored day-by-day sessions that can be marked done or skipped.
- **Diagnostic quizzes**: short multiple-choice checks per topic, marked on the server, that suggest a readiness state.
- **Resources**: YouTube videos matched to each topic and its course, search links when no API key is set, and a library of saved videos.
- **Dashboard**: today's sessions, upcoming exams and deadlines, top priorities and weekly progress, in light and dark themes.

The rules behind each feature (weights, thresholds, planner logic and the database tables) are described in [docs/how-it-works.md](docs/how-it-works.md).

## Tech stack

| Part | Technology |
|---|---|
| Frontend | React 19, Vite, Chart.js |
| Backend | Python 3.12, Flask, psycopg2 |
| Database | PostgreSQL (Neon in production) |
| Email | Any SMTP provider (Gmail, Brevo, SendGrid) |
| Videos | YouTube Data API v3 (optional) |
| Tests and lint | pytest, Ruff, oxlint, GitHub Actions |

## Project structure

```
backend/
  app.py              Creates the Flask app, CORS, security headers and error handlers
  routes/             API endpoints, one blueprint per area
    common.py         Request helpers, sign-in checks and JSON serializers
    auth.py           Sign up, sign in, sign out, password reset
    profile.py        Profile and weekly study hours
    courses.py        Dashboard summary, courses and deadlines
    topics.py         Topics, readiness, ordering and history
    planning.py       Priorities, study plan and sessions
    quizzes.py        Diagnostic quizzes
    resources.py      YouTube suggestions and saved videos
    suggestions.py    Program, course and topic suggestions
    system.py         Health check and admin endpoints
  db/                 Database access, one module per area (tables are created in schema.py)
  priority.py         Topic prioritization rules
  planner.py          Study plan builder
  quiz.py             Quiz marking and readiness suggestions
  validators.py       Input validation for every endpoint
  catalog.py          Program, course and topic suggestions (data in catalog_data.py)
  email_service.py    Sends sign-up and reset codes over SMTP
  youtube_service.py  YouTube search and the topic check behind it
  tests/              Unit tests
frontend/
  src/
    App.jsx           Restores the session and switches between public pages and the workspace
    api.js            fetch wrapper that sends the session token
    auth/             Landing, sign in, sign up and password reset pages
    workspace/        Signed-in pages and dialogs
    components/       Shared UI, toasts, charts and icons
    lib/              Router, validation, dates, formatting and program list
    styles/           Design tokens (light and dark), base, component and page styles
docs/
  how-it-works.md     Rules behind priorities, the planner, quizzes and the schema
render.yaml           One-click deployment of the API and website to Render
```

## Running it locally

You need Python 3.12 or newer, Node.js 22 or newer, and a PostgreSQL database. A free [Neon](https://neon.tech) database works, and so does a local PostgreSQL.

### 0. Get the code

```bash
git clone https://github.com/abdulrehman-mk/Study-pro.git
cd Study-pro
code .
```

On Windows, run the commands below in VS Code's terminal (PowerShell). If PowerShell blocks `.venv\Scripts\activate`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
```

Edit `backend/.env` and set `DATABASE_URL` to your real database (the sample value in the file does not work). For a local PostgreSQL, create an empty database called `studywise` first (in pgAdmin, or `psql -U postgres -c "CREATE DATABASE studywise;"`), then use:

```
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/studywise
```

For a Neon database, paste the connection string from the Neon dashboard. Sign-up codes are emailed, so also fill in the SMTP settings. To try it locally without email, leave `SMTP_HOST` empty and set `PRINT_EMAIL_CODES=true`: the code then appears in the backend terminal.

Then start the API:

```bash
python app.py
```

The terminal should show `Database connected and tables ready`. The API runs at http://127.0.0.1:5000. On every start it creates missing tables and upgrades tables from older StudyWise versions without deleting data. If a table with a StudyWise name has a layout it cannot use, it is renamed to `<table>_old_<date>` (rows kept) and a new one is made, and the terminal says so. If it stops with `Cannot start: ...`, the message names the problem: usually `DATABASE_URL` is missing or wrong. A fresh database has no accounts, so create one with **Create an account** before signing in.

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The frontend calls the API at http://localhost:5000 unless `VITE_API_URL` is set.

### Environment variables

Backend (`backend/.env`, template in `backend/.env.example`):

| Variable | Required | What it does |
|---|---|---|
| `DATABASE_URL` | Yes | PostgreSQL connection string, e.g. `postgresql://user:password@host/db?sslmode=require` |
| `SMTP_HOST`, `SMTP_PORT` | Yes | SMTP server for sign-up and reset codes |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | Usually | SMTP login (for Gmail, an app password) |
| `SMTP_FROM_EMAIL` | No | Sender shown on emails |
| `PRINT_EMAIL_CODES` | No | `true` prints sign-up and reset codes in the terminal when SMTP is not set. Local use only |
| `YOUTUBE_API_KEY` | No | Shows matched videos inside each topic. Empty means each topic shows search links instead |
| `FRONTEND_ORIGINS` | In production | Deployed frontend address(es) allowed by CORS, comma-separated |
| `TRUST_PROXY` | In production | `true` only behind a reverse proxy that sets `X-Forwarded-For` |
| `PORT` | No | API port, default 5000 |
| `FLASK_DEBUG` | No | `true` turns on the Werkzeug debugger. Local use only |
| `DB_POOL_MIN`, `DB_POOL_MAX` | No | Database connection pool size, default 1 and 10 |

Frontend (`frontend/.env`, template in `frontend/.env.example`):

| Variable | Required | What it does |
|---|---|---|
| `VITE_API_URL` | In production | Address of the API, e.g. `https://studywise-api.onrender.com` |

`.env` files are git-ignored. Never commit real credentials.

### Make an account an admin

New accounts are students. Admins also see the System status page. From `backend`:

```bash
flask --app app set-role student@university.edu admin
```

Use `student` instead of `admin` to remove the role.

## Tests and lint

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest            # unit tests, no database needed
ruff check . && ruff format --check .

cd ../frontend
npm run lint
npm run build
```

GitHub Actions runs all of these on every push and pull request.

## Deployment

`render.yaml` deploys the API and the website to Render's free tier, with the database on Neon.

1. On https://dashboard.render.com choose **New > Blueprint** and pick this repository.
2. When Render asks, give the API your `DATABASE_URL`, SMTP settings and optional `YOUTUBE_API_KEY`. Leave `FRONTEND_ORIGINS` and `VITE_API_URL` empty for now.
3. After the first deploy, set `VITE_API_URL` on the **studywise** site to the API's URL, and `FRONTEND_ORIGINS` on **studywise-api** to the site's URL. Redeploy both.

The free API sleeps after 15 minutes without requests, so open the site a minute before a demo.
