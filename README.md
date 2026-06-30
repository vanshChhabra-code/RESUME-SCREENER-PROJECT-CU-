# AI-Powered Resume Screener (ResumeRank)

An end-to-end web app that uses **sentence-transformer embeddings + cosine similarity** to semantically score resumes against job descriptions and performs **skill-gap analysis**.

Built as a Major Project (23ONMCR-753) for the MCA programme — Vansh Chhabra, O24MCA110510.

---

## Tech Stack

| Layer    | Technology                                        |
| -------- | ------------------------------------------------- |
| Frontend | React.js 18 + React Router + Axios + Recharts     |
| Backend  | Python Flask + Flask-JWT-Extended                 |
| Database | SQLite (default) / MySQL                          |
| ML / NLP | Sentence-Transformers (all-MiniLM-L6-v2)          |
| PDF      | pdfplumber                                        |
| Auth     | JWT + bcrypt                                      |

---

## Project Structure

```
resume-screener/
├── backend/
│   ├── app.py                  # Flask entry point
│   ├── config.py               # Configuration loader
│   ├── extensions.py           # SQLAlchemy / JWT / CORS instances
│   ├── requirements.txt
│   ├── models/                 # User, Job, Resume, Application
│   ├── routes/                 # auth, jobs, resumes, admin
│   ├── ml/semantic_scorer.py   # Sentence-Transformers semantic matching engine
│   ├── ml/ats.py               # ATS score (0–100) computation
│   ├── ml/embeddings.py        # all-MiniLM-L6-v2 singleton loader
│   ├── utils/                  # decorators, PDF parser
│   └── uploads/                # saved resume files
├── frontend/
│   ├── package.json
│   ├── public/index.html
│   └── src/
│       ├── App.js, index.js, styles.css
│       ├── context/AuthContext.js
│       ├── services/api.js
│       ├── components/         # Navbar, ProtectedRoute, ScoreBadge
│       └── pages/              # Login, Register, Dashboard, etc.
└── database/schema.sql         # Reference MySQL schema
```

---

## Setup — Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm   # optional (engine works without it)

cp .env.example .env

# SQLite is the default (no DB setup needed).
# For MySQL, edit .env and set DB_TYPE=mysql plus your credentials.
```

### Database

Make sure MySQL is running, then create the DB:

```bash
mysql -u root -p < ../database/schema.sql
```

(The Flask app's `db.create_all()` will also auto-create tables on first run.)

### Run the server

```bash
python app.py
# → http://localhost:5001
```

---

## Setup — Frontend

```bash
cd frontend
npm install
npm start
# → http://localhost:3000
```

---

## Usage Flow

1. **Register** as a Candidate, Recruiter, or Admin (`/register`).
2. **Recruiter** posts jobs with required skills.
3. **Candidate** uploads a PDF resume and clicks **Apply** on a job.
4. Backend extracts PDF text, computes:
   - Semantic cosine similarity via all-MiniLM-L6-v2 embeddings
   - Skill match ratio (required skills present in resume)
   - Weighted final score (70% semantic + 30% skill match)
5. Candidate sees their **score + matched / missing skills**.
6. Recruiter sees a **ranked list of applicants**.
7. **Admin** monitors users, jobs, applications, and overall stats.

---

## Key API Endpoints

| Method | Path                                  | Role        |
| ------ | ------------------------------------- | ----------- |
| POST   | /api/auth/register                    | All         |
| POST   | /api/auth/login                       | All         |
| GET    | /api/auth/me                          | Auth        |
| GET    | /api/jobs                             | Auth        |
| POST   | /api/jobs                             | Recruiter   |
| GET    | /api/jobs/mine                        | Recruiter   |
| GET    | /api/jobs/:id/applicants              | Recruiter   |
| POST   | /api/resumes/upload                   | Candidate   |
| POST   | /api/resumes/apply                    | Candidate   |
| GET    | /api/resumes/applications/mine        | Candidate   |
| GET    | /api/resumes/:id/download             | All authed  |
| GET    | /api/admin/stats                      | Admin       |
| GET    | /api/admin/users                      | Admin       |
| DELETE | /api/admin/users/:id                  | Admin       |

---

## Scoring Engine

`backend/ml/scorer.py`

```
final_score = 0.6 * cosine_similarity(TFIDF(resume, jd))
            + 0.4 * (matched_required_skills / total_required_skills)
```

Tune the weights at the bottom of `calculate_score()` for stricter
skill matching or looser text similarity as needed.

---

## Quick Manual Test

```bash
# Health check
curl http://localhost:5001/api/health

# Register a recruiter (admin role is NOT publicly registerable — see "Seed an admin" below)
curl -X POST http://localhost:5001/api/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"name":"Rec","email":"rec@test.com","password":"secret123","role":"recruiter"}'
```

### Seed an admin

Open a Flask shell after the server has run once (tables created):

```bash
cd backend
source venv/bin/activate
python -c "from app import app; from extensions import db; from models import User; \
  app.app_context().push(); \
  u = User(name='Admin', email='admin@test.com', role='admin'); \
  u.set_password('admin123'); db.session.add(u); db.session.commit(); print('Admin created')"
```

Subsequent admins can be created by an existing admin via `POST /api/admin/users`.

## Database Schema (Quick Reference)

Full schema is in `database/schema.sql`. Key tables:

- **users**: id, name, email, password_hash, role, created_at
- **jobs**: id, recruiter_id, title, description, required_skills, created_at
- **resumes**: id, candidate_id, file_path, original_filename, parsed_text, uploaded_at
- **applications**: id, candidate_id, job_id, resume_id, score, matched_skills, missing_skills, applied_at

## Tests

```bash
cd backend
pytest tests/ -v
```

---

## Roadmap / Future Scope

- Replace TF-IDF with a transformer embedding model (e.g. SentenceTransformers)
- Add bulk resume upload for recruiters
- Resume feedback generator (suggested phrasing improvements)
- Email notifications on new applicants
- Export ranked applicants to CSV / PDF

---

## Need Step-by-Step Setup?

See `SETUP.md` for a beginner-friendly, end-to-end local setup guide including
DB config, seeding demo data, and optional Ollama steps.

## License

Educational project — free to study, adapt, and extend.
