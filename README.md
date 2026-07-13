# Local Job Resume AI Assistant

A complete local-running AI-powered job hunting and resume tailoring assistant. Fetches jobs hourly, analyzes JDs, tailors your resume using a 5-agent AI pipeline, and tracks applications — all stored locally.

## Architecture

- **Frontend**: Next.js 14 + React + Tailwind CSS (Port 3000)
- **Backend**: Python FastAPI + APScheduler (Port 8000)
- **Database**: SQLite (local)
- **AI**: OpenAI API (configurable, provider-replaceable)
- **Resume**: python-docx for DOCX generation

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- OpenAI API Key

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Mac/Linux
# venv\Scripts\activate           # Windows

pip install -r requirements.txt
cp .env.example .env

# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here

uvicorn main:app --reload --port 8000
```

### Frontend Setup (new terminal)

```bash
cd frontend
npm install
npm run dev
```

### Open App
Visit: http://localhost:3000

## First Steps

1. **Upload Master Resume** — Go to Dashboard → Upload Master Resume (.docx recommended)
2. **Fetch Jobs** — Click "Fetch Jobs Now" to load 5 mock DevOps/SRE/Cloud jobs
3. **Manual JD** — Go to Manual JD → Google sample JD is pre-loaded → Click "Analyze JD" → "Generate Resume"
4. **View Resumes** — Go to Resumes → See match scores → Click Verify → Download
5. **Apply** — Go to Resumes → Select verified resumes → Apply Selected

## Features

### 5-Agent AI Pipeline
1. **JD Analyzer Agent** — Extracts skills, ATS keywords, experience requirements
2. **Resume Writer Agent** — Rewrites resume with JD alignment, updates 3 client sections
3. **Resume Match Agent** — Calculates match %, identifies missing skills
4. **Resume Quality Agent** — Checks format, blank spaces, duplicate bullets, ATS friendliness
5. **Final Review Agent** — Final gate check, confirms no fake claims

### Storage Structure
```
backend/storage/
├── master_resume/       # Your uploaded master resume
├── job_descriptions/    # Uploaded JD files
├── generated_resumes/   # AI-generated resumes
├── verified_resumes/    # Verified copies
├── exports/             # Exported files
├── logs/                # Application logs
└── archive/             # Archived old resumes
```

### Resume Naming Format
```
FirstName_LastName_Company_Role_MatchScore_YYYYMMDD_HHMM.docx
Example: Emmanuel_Polepaka_Google_Senior_DevOps_Engineer_96_20260713_1430.docx
```

## API Documentation
Visit: http://localhost:8000/docs (Swagger UI)

## Target Job Roles
AI Ops, DevOps, Cloud DevOps, SRE, Observability, Platform, Infrastructure, Solutions Engineer, AWS/Azure/GCP Cloud Engineer, Terraform, Deployment, AI Engineer, Automation, Kubernetes, Cloud Platform Engineer

## Environment Variables (.env)
```
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o
DATABASE_URL=sqlite:///./local_resume_ai.db
STORAGE_BASE_PATH=./storage
FETCH_INTERVAL_HOURS=1
CLEANUP_MODE=archive
RETENTION_DAYS=7
```

## Notes
- No cloud storage, no login, no Kubernetes required
- OpenAI API key required for AI features
- Mock jobs are always available for testing
- Auto-apply opens job link for manual submission only
