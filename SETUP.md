# Local Setup Guide (Backend + Frontend + DB + Ollama)

This guide is for sharing the project with a friend and running everything locally.

> **Internet required on first run** — the AI matching engine uses the
> `all-MiniLM-L6-v2` sentence-transformer model (~90 MB). It downloads
> automatically the first time the backend starts and is cached after that.

## 1) Prerequisites

- **Python:** 3.11+
- **Node.js:** 18+
- **npm:** comes with Node
- **MySQL:** 8+ (optional — SQLite is the default)
- **Ollama:** optional for local LLM features

Ports used:
- Backend: `http://localhost:5001`
- Frontend: `http://localhost:3000`
- Ollama: `http://localhost:11434`

Verify versions (optional):

```bash
python3 --version
node --version
npm --version
```

---

## 2) Backend Setup (Flask)

```bash
cd resume-screener/backend

# Create venv (use python3.11 explicitly if available)
python3.11 -m venv venv
# or on macOS Homebrew
/opt/homebrew/bin/python3.11 -m venv venv

source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
```

**Optional MySQL config** (SQLite is default):
- Open `backend/.env` and set:
  - `DB_TYPE=mysql`
  - `DB_HOST=localhost`
  - `DB_PORT=3306`
  - `DB_USER=root`
  - `DB_PASSWORD=your_mysql_password`
  - `DB_NAME=resume_screener_db`

**Example `backend/.env` block:**

```
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=resume_screener_db
```

Run the backend:

```bash
source venv/bin/activate
python app.py
```

Health check:

```bash
curl http://localhost:5001/api/health
```

---

## 3) Database Setup (Create DB + Schema)

### Option A — SQLite (default)
No setup required. The app creates `backend/resume_screener.db` automatically.
This is the simplest choice for local demos.

### Option B — MySQL
Start MySQL, then create the database and tables.

**Step 1 — Ensure MySQL is running**

**Step 2 — Create the DB + tables** (uses `database/schema.sql`):

```bash
cd resume-screener/backend
mysql -u root -p < ../database/schema.sql
```

**Step 3 — Confirm your `.env` DB config**

Make sure `DB_TYPE=mysql` is set in `backend/.env` and the values match your
local MySQL host, port, user, and password.

**Optional: create DB manually**

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS resume_screener_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### Schema Summary (Beginner Friendly)

Full schema is in `database/schema.sql`. Main tables:

- **users** (login + role)
- **jobs** (recruiter job postings)
- **resumes** (uploaded PDF metadata + parsed text)
- **applications** (candidate job applications + scores)
- **candidate_profiles** / **recruiter_profiles** (profile details)

---

## 4) Dummy Data (Seeder)

The project includes a full demo dataset (users, jobs, resumes, applications).
Run this after the backend dependencies are installed **and** the DB is ready:

```bash
cd resume-screener/backend
source venv/bin/activate
python seed.py
```

This **resets the database** and repopulates it with demo data.

If you switch DBs (SQLite ↔ MySQL), re-run the seeder.

### Demo credentials (created by `backend/seed.py`)

- **Admin:** `admin@demo.com` / `admin123`
- **Recruiter:** `meera@techcorp.com` / `pass123`
- **Recruiter:** `arjun@datalabs.com` / `pass123`
- **Candidate:** `aarav@demo.com` / `pass123`
- **Candidate:** `priya@demo.com` / `pass123`
- **Candidate:** `rohan@demo.com` / `pass123`
- **Candidate:** `sneha@demo.com` / `pass123`
- **Candidate:** `karan@demo.com` / `pass123`

---

## 5) Frontend Setup (React)

```bash
cd resume-screener/frontend
npm install
npm start
```

Open:
- `http://localhost:3000`

The frontend proxies API calls to `http://localhost:5001`.

---

## 6) Ollama (Optional Local LLM)

The app uses Ollama for generating job descriptions and tailoring resumes.
If Ollama is not running, the app falls back to deterministic templates.

1) Install Ollama: https://ollama.com
2) Start the server (if not auto-started):

```bash
ollama serve
```

3) Pull the model used in code (`backend/ml/llm.py`):

```bash
ollama pull llama3.2:3b
```

---

## 7) Run Everything (Two Terminals)

**Terminal A — Backend**
```bash
cd resume-screener/backend
source venv/bin/activate
python app.py
```

**Terminal B — Frontend**
```bash
cd resume-screener/frontend
npm start
```

If port `3000` is busy, React will prompt to use another port (e.g. `3001` or `3003`).

---

## 8) Notes

- `database/schema.sql` provides the MySQL schema.
- `backend/seed.py` creates all dummy data and demo logins.
- SQLite is easiest for local demos; MySQL is optional.
