import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from models.database import create_tables, SessionLocal, seed_default_settings, seed_default_sources
from services.scheduler import start_scheduler, stop_scheduler
from routers import health, dashboard, resume, manual_jd, jobs, applications, sources, settings, cleanup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Local Job Resume AI Assistant...")
    create_tables()
    db = SessionLocal()
    seed_default_settings(db)
    seed_default_sources(db)
    db.close()
    base = os.getenv("STORAGE_BASE_PATH", "./storage")
    for folder in ["master_resume", "job_descriptions", "generated_resumes",
                   "verified_resumes", "exports", "logs", "archive"]:
        os.makedirs(os.path.join(base, folder), exist_ok=True)
    fetch_interval = int(os.getenv("FETCH_INTERVAL_HOURS", "1"))
    start_scheduler(fetch_interval)
    logger.info("Backend ready!")
    yield
    stop_scheduler()
    logger.info("Backend shutdown")


app = FastAPI(
    title="Local Job Resume AI Assistant",
    description="AI-powered local job hunting and resume tailoring assistant",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(resume.router)
app.include_router(manual_jd.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(sources.router)
app.include_router(settings.router)
app.include_router(cleanup.router)

@app.get("/")
async def root():
    return {"message": "Local Job Resume AI Assistant API", "docs": "/docs", "status": "running"}
