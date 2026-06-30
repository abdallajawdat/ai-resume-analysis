from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.core.config import settings
from app.api.routes import router as api_router

# Create tables on startup if they don't exist (Alembic can replace this later)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Resume / Job Matching System",
    description="Scores resume-to-job-description fit, finds skill gaps, rewrites bullets, and suggests projects.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    return {"message": "AI Resume / Job Matching System API", "docs": "/docs"}
