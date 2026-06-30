# Matchlight — AI Resume / Job Matching System

A full-stack web app that scores how well a resume matches a job description, explains the score transparently, finds skill gaps, rewrites weak CV bullets, and suggests portfolio projects to close those gaps.

Built as a production-style portfolio project: FastAPI + PostgreSQL backend, React + Tailwind frontend, Dockerized, with a configurable AI layer that works **with or without** an OpenAI API key.

---

## Features

- **Resume input** — paste text, or upload a `.pdf` / `.docx` / `.txt` file.
- **Transparent match score (0–100)** — never decided purely by an LLM. It's a weighted combination of TF-IDF/embedding semantic similarity, skill keyword overlap, tools/platforms overlap, education signals, and soft-skill signals, each with a visible explanation.
- **Category breakdown** — Technical Skills, Experience Relevance, Tools/Platforms, Education/Certifications, Soft Skills.
- **Skill gap analysis** — skills present, partially demonstrated, and missing, each missing skill tagged High/Medium/Low priority with a reason.
- **CV bullet rewriter** — turns weak/generic bullets into stronger, keyword-aligned ones without inventing fake experience.
- **Project suggestions** — 3–5 portfolio project ideas mapped to the exact skills you're missing, each with tech stack, difficulty, time estimate, and a ready-to-use CV bullet.
- **Report page** — all of the above in one clean dashboard view, with a "copy report" action.
- **History page** — every past analysis stored in PostgreSQL, viewable and deletable.
- **Dual AI mode** — set `OPENAI_API_KEY` for LLM-generated explanations/rewrites/suggestions and OpenAI embeddings; leave it empty and the app runs fully locally with TF-IDF similarity + rule-based templates. Either way it works out of the box.

---

## Architecture

```
ai-resume-job-matcher/
  backend/        FastAPI app (scoring engine, AI provider, file parsing, REST API)
  frontend/       React + Vite + Tailwind dashboard
  docker-compose.yml
```

**Request flow:** frontend sends resume (text or file) + job description → backend parses file if needed → rule-based skill extractor pulls required/present skills → scoring engine computes the weighted, explainable match score → AI provider (OpenAI or local templates) generates the prose explanation, bullet rewrites, and project suggestions → result is saved to Postgres and returned → frontend renders the report.

**Why the score isn't "just ask the LLM":** category scores are computed from concrete signals (cosine similarity, keyword hit ratios) defined in `backend/app/services/scoring.py`, so the number is reproducible and explainable. The LLM (when available) is only used to generate *prose* around numbers that are already decided — never to invent the score itself.

**API endpoints:**

| Method | Path | Description |
|---|---|---|
| POST | `/api/analyze` | Run a full analysis (multipart form: `jd_text`, plus `resume_text` or `resume_file`) |
| GET | `/api/analyses` | List past analyses (id, date, job title, company, score) |
| GET | `/api/analyses/{id}` | Full analysis detail |
| DELETE | `/api/analyses/{id}` | Delete an analysis |
| GET | `/api/health` | Health check + current AI mode |

Interactive API docs are auto-generated at `http://localhost:8000/docs`.

---

## Tech Stack

**Frontend:** React, Vite, Tailwind CSS, Axios, React Router
**Backend:** Python, FastAPI, Pydantic, Uvicorn, SQLAlchemy
**Database:** PostgreSQL
**AI/NLP:** scikit-learn (TF-IDF cosine similarity, local mode), OpenAI API (chat + embeddings, optional), rule-based skill dictionary
**File parsing:** `pypdf`, `python-docx`
**DevOps:** Docker, Docker Compose

---

## Quick Start (Docker — recommended)

```bash
git clone <your-repo-url>
cd ai-resume-job-matcher

cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
# Optional: open backend/.env and paste an OPENAI_API_KEY to enable AI mode.
# Leave it blank to run fully offline in local mode.

docker compose up --build
```

- Frontend: http://localhost:5173
- Backend docs: http://localhost:8000/docs
- Postgres: localhost:5432 (user/pass: `postgres` / `postgres`, db: `resume_matcher`)

Stop with `docker compose down` (add `-v` to also wipe the database volume).

---

## Local Setup (without Docker)

### 1. Database
Install PostgreSQL locally and create a database:
```bash
createdb resume_matcher
```

### 2. Backend (Mac/Linux/Windows — same commands, use a Unix-like shell on Windows e.g. Git Bash or WSL)
```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# edit .env -> DATABASE_URL=postgresql://postgres:postgres@localhost:5432/resume_matcher
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Visit http://localhost:5173.

---

## Testing

```bash
cd backend
pip install -r requirements-dev.txt
pytest -v
```

Includes tests for the health check, full `/analyze` pipeline, validation errors, and the list/get/delete lifecycle. All use an isolated SQLite DB so no Postgres is required to run them.

### Manual testing checklist
- [ ] Paste a resume + JD with overlapping skills → score should be in the 60–90 range with skills marked "present"
- [ ] Paste a resume + JD with mostly unrelated skills → score should be low, with several "High" priority missing skills
- [ ] Upload a `.pdf` resume → text extracts and analysis runs
- [ ] Upload a `.docx` resume → text extracts and analysis runs
- [ ] Run an analysis, then check the History page shows it with the correct score
- [ ] Delete an analysis from History → it disappears and a 404 is returned for that id
- [ ] Run with `OPENAI_API_KEY` empty → app still fully works (local mode badge shown in report)
- [ ] Run with a valid `OPENAI_API_KEY` → report shows "AI-Enhanced" badge, explanations read more naturally

### Sample resume text
```
Jane Smith
- Responsible for building internal dashboards using Python and React
- Worked on CI/CD pipelines with Docker
- Familiar with machine learning concepts
Bachelor of Science in Computer Engineering
```

### Sample job description
```
Backend Engineer at Initech.
Required skills: Python, FastAPI, PostgreSQL, Docker, AWS, communication, leadership.
```

### Expected output (local mode, approximate)
Overall score in the 30–45 range; `python` and `docker` listed under "present"; `fastapi`, `postgresql`, `aws`, `communication`, `leadership` listed under "missing" with priority tags; 2–3 rewritten bullets; project suggestions for AWS and the missing soft skills.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `docker compose up` fails on `db` healthcheck | Give Postgres a few extra seconds on first boot, or run `docker compose up db` alone first |
| Backend can't connect to Postgres locally | Make sure `DATABASE_URL` in `backend/.env` points to `localhost:5432` (not `db`, which only works inside Docker) |
| `403`/CORS errors in browser console | Confirm `FRONTEND_ORIGIN` in `backend/.env` matches the URL you're loading the frontend from |
| PDF upload returns 422 "could not extract text" | The PDF is likely a scanned image with no text layer — try the "paste text" mode instead |
| OpenAI calls silently fall back to local mode | Check the backend logs for `[ai_provider] OpenAI call failed...` — usually an invalid/expired key or no internet access in the container |
| Frontend shows network error on analyze | Confirm `VITE_API_URL` in `frontend/.env` matches where the backend is actually running |

---

## Future Improvements

- Swap TF-IDF for a local sentence-transformers model as a closer-to-OpenAI-quality offline embedding option
- Add user accounts so history is scoped per user instead of global
- Support batch analysis (one resume against many job descriptions)
- Export the report as a downloadable PDF
- Add Alembic migrations instead of `create_all` for schema changes
- A/B test different bullet-rewrite prompt strategies and let the user pick a tone (concise vs. detailed)

---

## What to Put on Your CV

> Built Matchlight, a full-stack AI resume-matching platform (React, FastAPI, PostgreSQL, Docker) that scores resume-to-job fit using a transparent, weighted scoring engine combining TF-IDF/embedding similarity with rule-based skill extraction; integrated an OpenAI-powered explanation, bullet-rewriting, and project-recommendation layer with a fully offline fallback mode.

**Bullet variations:**
- Designed and implemented a transparent, multi-factor resume-matching algorithm (semantic similarity + skill-overlap scoring) in Python/FastAPI, avoiding black-box LLM scoring.
- Built a dual-mode AI architecture (OpenAI API / local rule-based fallback) so the application remains fully functional without external API access.
- Shipped a Dockerized full-stack app (React + FastAPI + PostgreSQL) with a REST API, automated tests, and a CI-ready project structure.

## GitHub Description
> AI-powered resume/job-matching platform — transparent scoring, skill-gap analysis, CV bullet rewriting, and project recommendations. React · FastAPI · PostgreSQL · Docker · OpenAI (optional).

## LinkedIn Post Draft
> I built Matchlight, a full-stack app that scores how well your resume matches a job description — and tells you *why*. Instead of relying on a black-box LLM score, it combines semantic similarity, skill-overlap analysis, and rule-based extraction into a transparent, explainable score, then uses AI to rewrite weak bullet points and suggest portfolio projects that close real skill gaps. Built with React, FastAPI, PostgreSQL, and Docker, with a fully offline fallback mode so it works with or without an OpenAI key. Would love feedback! #buildinpublic #softwareengineering #AI

---

## Screenshots

_Add screenshots here after running the app locally:_
- `docs/screenshot-home.png` — input page
- `docs/screenshot-report.png` — match report
- `docs/screenshot-history.png` — history page
