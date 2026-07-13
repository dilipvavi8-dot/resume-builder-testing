from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./local_resume_ai.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500))
    company = Column(String(500))
    vendor_name = Column(String(500))
    location = Column(String(500))
    remote_type = Column(String(100))
    employment_type = Column(String(100))
    posted_date = Column(String(100))
    source_url = Column(String(2000))
    source_type = Column(String(100))
    job_description = Column(Text)
    experience_required = Column(String(100))
    required_skills = Column(Text)
    preferred_skills = Column(Text)
    cloud_platform = Column(String(200))
    role_type = Column(String(200))
    match_score = Column(Float, default=0.0)
    recommendation = Column(String(200))
    status = Column(String(100), default="new")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resume_versions = relationship("ResumeVersion", back_populates="job")


class ManualJD(Base):
    __tablename__ = "manual_jds"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500))
    company = Column(String(500))
    location = Column(String(500))
    jd_text = Column(Text)
    required_skills = Column(Text)
    preferred_skills = Column(Text)
    experience_required = Column(String(100))
    cloud_platform = Column(String(200))
    role_type = Column(String(200))
    match_score = Column(Float, default=0.0)
    recommendation = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    resume_versions = relationship("ResumeVersion", back_populates="manual_jd")


class ResumeVersion(Base):
    __tablename__ = "resume_versions"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)
    manual_jd_id = Column(Integer, ForeignKey("manual_jds.id"), nullable=True)
    resume_name = Column(String(500))
    docx_path = Column(String(1000))
    pdf_path = Column(String(1000))
    match_score = Column(Float, default=0.0)
    ats_keyword_score = Column(Float, default=0.0)
    format_quality_score = Column(Float, default=0.0)
    client_update_score = Column(Float, default=0.0)
    blank_space_check = Column(String(50), default="Pending")
    duplicate_bullet_check = Column(String(50), default="Pending")
    verification_status = Column(String(50), default="unverified")
    company = Column(String(500))
    role_title = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    job = relationship("Job", back_populates="resume_versions")
    manual_jd = relationship("ManualJD", back_populates="resume_versions")
    agent_reviews = relationship("AgentReview", back_populates="resume")
    applications = relationship("Application", back_populates="resume")


class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=True)
    resume_id = Column(Integer, ForeignKey("resume_versions.id"), nullable=True)
    company = Column(String(500))
    role_title = Column(String(500))
    job_link = Column(String(2000))
    status = Column(String(100), default="pending")
    applied_date = Column(String(100))
    recruiter_name = Column(String(500))
    follow_up_date = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resume = relationship("ResumeVersion", back_populates="applications")


class JobSource(Base):
    __tablename__ = "job_sources"
    id = Column(Integer, primary_key=True, index=True)
    source_name = Column(String(200))
    source_url = Column(String(2000))
    source_type = Column(String(100))
    active = Column(Boolean, default=True)
    last_fetched_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AgentReview(Base):
    __tablename__ = "agent_reviews"
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resume_versions.id"))
    agent_name = Column(String(200))
    review_status = Column(String(100))
    score = Column(Float, default=0.0)
    comments = Column(Text)
    missing_items = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    resume = relationship("ResumeVersion", back_populates="agent_reviews")


class DailyFetchLog(Base):
    __tablename__ = "daily_fetch_logs"
    id = Column(Integer, primary_key=True, index=True)
    fetch_time = Column(DateTime, default=datetime.utcnow)
    jobs_found = Column(Integer, default=0)
    jobs_saved = Column(Integer, default=0)
    duplicates_removed = Column(Integer, default=0)
    errors = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class Setting(Base):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True, index=True)
    setting_name = Column(String(200), unique=True)
    setting_value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def create_tables():
    Base.metadata.create_all(bind=engine)


def seed_default_settings(db):
    defaults = [
        ("hourly_fetch_enabled", "true"),
        ("fetch_interval_hours", "1"),
        ("cleanup_enabled", "true"),
        ("cleanup_time", "00:00"),
        ("cleanup_mode", "archive"),
        ("retention_days", "7"),
        ("storage_base_path", "./storage"),
        ("openai_model", "gpt-4o"),
    ]
    for name, value in defaults:
        existing = db.query(Setting).filter(Setting.setting_name == name).first()
        if not existing:
            db.add(Setting(setting_name=name, setting_value=value))
    db.commit()


def seed_default_sources(db):
    sources = [
        {"source_name": "Mock Jobs", "source_url": "mock://internal", "source_type": "mock"},
        {"source_name": "Greenhouse", "source_url": "https://boards-api.greenhouse.io", "source_type": "greenhouse"},
        {"source_name": "Lever", "source_url": "https://api.lever.co", "source_type": "lever"},
    ]
    for s in sources:
        existing = db.query(JobSource).filter(JobSource.source_name == s["source_name"]).first()
        if not existing:
            db.add(JobSource(**s))
    db.commit()
