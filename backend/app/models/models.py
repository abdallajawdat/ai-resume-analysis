from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON
from sqlalchemy.sql import func

from app.core.database import Base


class Analysis(Base):
    """A single resume-vs-job-description analysis run."""

    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_title = Column(String(255), nullable=True)
    company = Column(String(255), nullable=True)

    resume_text = Column(Text, nullable=False)
    jd_text = Column(Text, nullable=False)

    overall_score = Column(Float, nullable=False)
    category_scores = Column(JSON, nullable=False)  # {category: {score, explanation}}

    skills_present = Column(JSON, nullable=False)   # [str]
    skills_missing = Column(JSON, nullable=False)   # [{skill, priority, why}]
    skills_partial = Column(JSON, nullable=False)   # [str]

    rewritten_bullets = Column(JSON, nullable=False)   # [{original, improved, why}]
    suggested_projects = Column(JSON, nullable=False)  # [{title, ...}]

    explanation = Column(Text, nullable=True)
    ai_mode = Column(String(20), nullable=False, default="local")
