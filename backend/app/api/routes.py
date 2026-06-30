from typing import Optional

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.models.models import Analysis
from app.schemas import schemas
from app.services import file_parser, scoring, ai_provider

router = APIRouter()


@router.get("/health", response_model=schemas.HealthResponse)
def health():
    return {"status": "ok", "ai_mode": settings.AI_MODE}


@router.post("/analyze", response_model=schemas.AnalysisResponse)
async def analyze(
    db: Session = Depends(get_db),
    jd_text: str = Form(...),
    resume_text: Optional[str] = Form(None),
    resume_file: Optional[UploadFile] = File(None),
):
    """
    Accepts EITHER pasted resume_text OR an uploaded resume_file (pdf/docx/txt).
    Runs the full pipeline: parse -> score -> AI explain/rewrite/suggest -> persist.
    """
    if not resume_file and not resume_text:
        raise HTTPException(status_code=400, detail="Provide resume_text or resume_file.")

    if resume_file:
        final_resume_text = await file_parser.extract_resume_text(resume_file)
    else:
        final_resume_text = resume_text.strip()

    if not final_resume_text:
        raise HTTPException(status_code=422, detail="Resume text is empty after parsing.")
    if not jd_text or not jd_text.strip():
        raise HTTPException(status_code=422, detail="Job description text is required.")

    score_data = scoring.score_analysis(final_resume_text, jd_text)
    job_title, company = scoring.extract_job_title_and_company(jd_text)

    explanation = ai_provider.generate_overall_explanation(final_resume_text, jd_text, score_data)
    bullets = ai_provider.rewrite_bullets(
        final_resume_text, jd_text, [s["skill"] for s in score_data["skills_missing"]]
    )
    projects = ai_provider.suggest_projects(score_data["skills_missing"], jd_text)

    record = Analysis(
        job_title=job_title,
        company=company,
        resume_text=final_resume_text,
        jd_text=jd_text,
        overall_score=score_data["overall_score"],
        category_scores=score_data["category_scores"],
        skills_present=score_data["skills_present"],
        skills_missing=score_data["skills_missing"],
        skills_partial=score_data["skills_partial"],
        rewritten_bullets=bullets,
        suggested_projects=projects,
        explanation=explanation,
        ai_mode=settings.AI_MODE,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/analyses", response_model=list[schemas.AnalysisListItem])
def list_analyses(db: Session = Depends(get_db)):
    return db.query(Analysis).order_by(Analysis.created_at.desc()).all()


@router.get("/analyses/{analysis_id}", response_model=schemas.AnalysisResponse)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    record = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return record


@router.delete("/analyses/{analysis_id}")
def delete_analysis(analysis_id: int, db: Session = Depends(get_db)):
    record = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    db.delete(record)
    db.commit()
    return {"deleted": True, "id": analysis_id}
