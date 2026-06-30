"""
Simple backend tests using FastAPI's TestClient.

Run with:  pytest -v
Requires:  pip install pytest httpx
"""

import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_pytest.db")

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

SAMPLE_RESUME = """
Jane Smith
- Responsible for building internal dashboards using Python and React
- Worked on CI/CD pipelines with Docker
- Familiar with machine learning concepts
Bachelor of Science in Computer Engineering
"""

SAMPLE_JD = """
Backend Engineer at Initech.
Required skills: Python, FastAPI, PostgreSQL, Docker, AWS, communication, leadership.
"""


def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_analyze_with_pasted_text():
    res = client.post(
        "/api/analyze",
        data={"jd_text": SAMPLE_JD, "resume_text": SAMPLE_RESUME},
    )
    assert res.status_code == 200
    body = res.json()
    assert 0 <= body["overall_score"] <= 100
    assert "technical_skills" in body["category_scores"]
    assert isinstance(body["skills_missing"], list)
    assert isinstance(body["rewritten_bullets"], list)
    assert isinstance(body["suggested_projects"], list)


def test_analyze_requires_resume():
    res = client.post("/api/analyze", data={"jd_text": SAMPLE_JD})
    assert res.status_code == 400


def test_analyze_requires_jd():
    res = client.post("/api/analyze", data={"resume_text": SAMPLE_RESUME})
    assert res.status_code == 422  # missing required form field


def test_list_and_get_and_delete_analysis():
    create = client.post(
        "/api/analyze",
        data={"jd_text": SAMPLE_JD, "resume_text": SAMPLE_RESUME},
    )
    analysis_id = create.json()["id"]

    listed = client.get("/api/analyses")
    assert listed.status_code == 200
    assert any(item["id"] == analysis_id for item in listed.json())

    fetched = client.get(f"/api/analyses/{analysis_id}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == analysis_id

    deleted = client.delete(f"/api/analyses/{analysis_id}")
    assert deleted.status_code == 200

    missing = client.get(f"/api/analyses/{analysis_id}")
    assert missing.status_code == 404
