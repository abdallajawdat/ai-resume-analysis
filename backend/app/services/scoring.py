"""
Transparent, deterministic scoring engine.

Per project requirements, the match score is NEVER decided purely by an LLM's
opinion. It's a weighted combination of:
  - semantic similarity (TF-IDF cosine similarity by default; OpenAI
    embeddings cosine similarity if OPENAI_API_KEY is set)
  - skill keyword overlap
  - experience/education keyword relevance

Weights are explicit and documented so the score is explainable.
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services import skill_extractor

WEIGHTS = {
    "technical_skills": 0.35,
    "experience_relevance": 0.25,
    "tools_platforms": 0.15,
    "education_certifications": 0.10,
    "soft_skills": 0.15,
}

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "b.sc", "m.sc", "degree", "certified",
    "certification", "university", "college",
]

EXPERIENCE_KEYWORDS = [
    "years of experience", "experience in", "internship", "intern",
    "led", "built", "developed", "designed", "managed", "implemented",
    "delivered", "shipped", "deployed",
]


def _tfidf_similarity(resume_text: str, jd_text: str) -> float:
    """Cosine similarity between resume and JD using TF-IDF. Returns 0-1."""
    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform([resume_text, jd_text])
        sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return float(max(0.0, min(1.0, sim)))
    except ValueError:
        # Happens if texts are empty/only stopwords
        return 0.0


def _openai_embedding_similarity(resume_text: str, jd_text: str) -> float | None:
    """Embeddings via Gemini API — returns None to fall back to TF-IDF (Gemini
    embedding API requires a separate setup, so we keep TF-IDF as the default
    similarity method and let Gemini handle the prose generation only)."""
    return None
    try:
        from openai import OpenAI
        import numpy as np

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.embeddings.create(
            model=settings.OPENAI_EMBEDDING_MODEL,
            input=[resume_text[:8000], jd_text[:8000]],
        )
        a = np.array(resp.data[0].embedding)
        b = np.array(resp.data[1].embedding)
        sim = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
        return max(0.0, min(1.0, sim))
    except Exception:
        return None


def _keyword_hit_ratio(text: str, keywords: list[str]) -> float:
    text_lower = text.lower()
    hits = sum(1 for kw in keywords if kw in text_lower)
    return hits / len(keywords) if keywords else 0.0


def score_analysis(resume_text: str, jd_text: str) -> dict:
    """
    Returns a dict:
    {
      overall_score: float (0-100),
      category_scores: {category: {score, explanation}},
      skills_present, skills_partial, skills_missing (with priority/why)
    }
    """
    required_skills = skill_extractor.extract_required_skills(jd_text)
    resume_skills = skill_extractor.extract_resume_skills(resume_text)

    present, partial, missing = skill_extractor.classify_skill_gap(
        required_skills, resume_skills, resume_text
    )

    # --- Technical skills score: overlap ratio of required skills present ---
    if required_skills:
        skill_overlap = len(present) / len(required_skills)
    else:
        skill_overlap = 0.5  # neutral if JD lists no recognizable skills
    technical_score = round(skill_overlap * 100, 1)

    # --- Semantic similarity (used to weight experience relevance) ---
    semantic_sim = _openai_embedding_similarity(resume_text, jd_text)
    used_openai_embeddings = semantic_sim is not None
    if semantic_sim is None:
        semantic_sim = _tfidf_similarity(resume_text, jd_text)

    experience_hits = _keyword_hit_ratio(resume_text, EXPERIENCE_KEYWORDS)
    experience_score = round(((semantic_sim * 0.6) + (experience_hits * 0.4)) * 100, 1)

    # --- Tools/platforms: subset of skill dictionary related to infra/tools ---
    tools_keywords = {"docker", "kubernetes", "aws", "azure", "gcp", "git",
                       "jira", "figma", "tableau", "power bi", "excel", "linux"}
    tools_required = required_skills & tools_keywords
    tools_present = present_set = set(present) & tools_keywords
    if tools_required:
        tools_score = round((len(tools_present & tools_required) / len(tools_required)) * 100, 1)
    else:
        tools_score = round(min(100, len(tools_present) * 20), 1)

    # --- Education/certifications ---
    edu_hits = _keyword_hit_ratio(resume_text, EDUCATION_KEYWORDS)
    education_score = round(edu_hits * 100, 1)

    # --- Soft skills ---
    soft_keywords = {"communication", "leadership", "teamwork", "problem solving",
                      "project management", "mentoring", "collaboration",
                      "time management", "critical thinking", "adaptability"}
    soft_required = required_skills & soft_keywords
    soft_present = set(present) & soft_keywords
    if soft_required:
        soft_score = round((len(soft_present & soft_required) / len(soft_required)) * 100, 1)
    else:
        soft_score = round(min(100, len(soft_present) * 25), 1)

    overall = (
        technical_score * WEIGHTS["technical_skills"]
        + experience_score * WEIGHTS["experience_relevance"]
        + tools_score * WEIGHTS["tools_platforms"]
        + education_score * WEIGHTS["education_certifications"]
        + soft_score * WEIGHTS["soft_skills"]
    )
    overall = round(overall, 1)

    category_scores = {
        "technical_skills": {
            "score": technical_score,
            "explanation": (
                f"{len(present)} of {len(required_skills) or 'an unspecified number of'} "
                f"required technical skills/keywords found in the resume."
            ),
        },
        "experience_relevance": {
            "score": experience_score,
            "explanation": (
                f"Semantic similarity between resume and job description is "
                f"{round(semantic_sim * 100, 1)}% "
                f"({'OpenAI embeddings' if used_openai_embeddings else 'TF-IDF cosine similarity'}), "
                f"combined with detection of {round(experience_hits * len(EXPERIENCE_KEYWORDS))} "
                f"experience-oriented phrases."
            ),
        },
        "tools_platforms": {
            "score": tools_score,
            "explanation": f"Tools/platforms overlap: {sorted(tools_present)} found in resume.",
        },
        "education_certifications": {
            "score": education_score,
            "explanation": "Based on presence of degree/certification-related keywords in the resume.",
        },
        "soft_skills": {
            "score": soft_score,
            "explanation": f"Soft skill keywords found: {sorted(soft_present) or 'none detected'}.",
        },
    }

    missing_with_priority = [
        {
            "skill": skill,
            "priority": skill_extractor.priority_for_skill(skill, jd_text),
            "why": f"'{skill}' is explicitly mentioned in the job description but not found in the resume.",
        }
        for skill in missing
    ]

    return {
        "overall_score": overall,
        "category_scores": category_scores,
        "skills_present": present,
        "skills_partial": partial,
        "skills_missing": missing_with_priority,
        "used_openai_embeddings": used_openai_embeddings,
    }


def extract_job_title_and_company(jd_text: str) -> tuple[str | None, str | None]:
    """Best-effort heuristic extraction from the first lines of a JD."""
    lines = [l.strip() for l in jd_text.strip().splitlines() if l.strip()][:5]
    job_title = None
    company = None
    title_pattern = re.compile(r"(?i)\b(engineer|developer|scientist|analyst|manager|designer|intern)\b")
    for line in lines:
        if not job_title and title_pattern.search(line) and len(line) < 80:
            job_title = line
        match = re.search(r"(?i)at\s+([A-Z][A-Za-z0-9&.,\- ]{1,40})", line)
        if not company and match:
            company = match.group(1).strip()
    return job_title, company
