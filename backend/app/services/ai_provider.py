"""
AI provider abstraction. Two modes:
  - 'openai': uses OpenAI chat completions for richer text generation
  - 'local' : uses template/rule-based generation, no external API calls

The scoring numbers themselves (see scoring.py) are NEVER produced by this
module -- this module only produces *explanatory text*, bullet rewrites and
project suggestions, which are reasonable to delegate to an LLM when available.
"""

import json
from app.core.config import settings


def get_ai_mode() -> str:
    return settings.AI_MODE


def _call_openai_json(system_prompt: str, user_prompt: str) -> dict | None:
    """Calls OpenAI chat completion expecting a JSON object response."""
    if not settings.OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        completion = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        content = completion.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        print(f"[ai_provider] OpenAI call failed, falling back to local mode: {e}")
        return None


def generate_overall_explanation(resume_text: str, jd_text: str, score_data: dict) -> str:
    if settings.AI_MODE == "openai":
        result = _call_openai_json(
            system_prompt=(
                "You are a career coach explaining a resume-to-job match score. "
                "Be honest, specific, and concise (3-5 sentences). "
                "Respond as JSON: {\"explanation\": \"...\"}"
            ),
            user_prompt=json.dumps({
                "overall_score": score_data["overall_score"],
                "category_scores": score_data["category_scores"],
                "skills_missing": score_data["skills_missing"],
            }),
        )
        if result and "explanation" in result:
            return result["explanation"]

    # Local fallback: template built from already-computed transparent scores
    score = score_data["overall_score"]
    missing_count = len(score_data["skills_missing"])
    tier = "strong" if score >= 75 else "moderate" if score >= 50 else "weak"
    return (
        f"This is a {tier} match at {score}/100. The score combines semantic "
        f"similarity, skill keyword overlap, tools/platforms, education, and soft "
        f"skills (see category breakdown). {missing_count} required skill(s) from "
        f"the job description were not found in the resume, which is the main "
        f"factor pulling the score down. Addressing those gaps (see 'Missing Skills' "
        f"and 'Suggested Projects' below) would meaningfully raise this score."
    )


def rewrite_bullets(resume_text: str, jd_text: str, skills_missing: list[str]) -> list[dict]:
    if settings.AI_MODE == "openai":
        result = _call_openai_json(
            system_prompt=(
                "You are a resume coach. Find 3 to 6 weak/generic bullet points in the "
                "resume and rewrite them to be stronger, with measurable impact and "
                "job-aligned keywords. NEVER invent experience, tools, or metrics the "
                "person didn't have -- only rephrase/strengthen existing claims. "
                "Respond as JSON: {\"bullets\": [{\"original\":..., \"improved\":..., \"why\":...}]}"
            ),
            user_prompt=json.dumps({"resume_text": resume_text, "jd_text": jd_text}),
        )
        if result and "bullets" in result and result["bullets"]:
            return result["bullets"]

    # Local fallback: simple heuristic rewriting of bullet-like lines
    candidates = [
        line.strip("-•* \t")
        for line in resume_text.splitlines()
        if line.strip().startswith(("-", "•", "*")) and len(line.strip()) > 15
    ]
    weak_starters = ("responsible for", "worked on", "helped with", "involved in", "tasked with")
    weak_bullets = [
        b for b in candidates if b.lower().startswith(weak_starters)
    ] or candidates[:6]

    rewritten = []
    for bullet in weak_bullets[:6]:
        improved = bullet
        for starter in weak_starters:
            if improved.lower().startswith(starter):
                improved = improved[len(starter):].strip()
                improved = improved[0].upper() + improved[1:] if improved else improved
                break
        action_verbs = ["Built", "Led", "Designed", "Implemented", "Optimized"]
        verb = action_verbs[hash(bullet) % len(action_verbs)]
        improved = f"{verb} {improved}" if not improved[:1].isupper() else improved
        if not any(ch.isdigit() for ch in improved):
            improved += " (quantify impact here, e.g. % improvement, time saved, users reached)"
        rewritten.append({
            "original": bullet,
            "improved": improved,
            "why": (
                "Replaced passive/vague phrasing with an action verb and flagged where "
                "a measurable outcome should be added; keeps the original claim honest."
            ),
        })
    return rewritten


def suggest_projects(skills_missing: list[dict], jd_text: str) -> list[dict]:
    missing_names = [s["skill"] for s in skills_missing][:8]

    if settings.AI_MODE == "openai":
        result = _call_openai_json(
            system_prompt=(
                "Suggest 3 to 5 portfolio projects a candidate could build to fill "
                "the given skill gaps for this target job. For each, include title, "
                "skills_demonstrated (list), description, tech_stack (list), "
                "difficulty (Beginner/Intermediate/Advanced), estimated_time, and a "
                "cv_bullet they could add after finishing it. "
                "Respond as JSON: {\"projects\": [...]}"
            ),
            user_prompt=json.dumps({"missing_skills": missing_names, "jd_text": jd_text}),
        )
        if result and "projects" in result and result["projects"]:
            return result["projects"]

    # Local fallback: template projects per missing skill, deduplicated & capped
    templates = {
        "docker": {
            "title": "Containerize a Full-Stack App with Docker Compose",
            "description": "Take an existing app (or build a small CRUD app) and containerize the frontend, backend, and database with Docker Compose, including a multi-stage build.",
            "tech_stack": ["Docker", "Docker Compose", "FastAPI", "PostgreSQL"],
            "difficulty": "Beginner",
            "estimated_time": "1 week",
        },
        "kubernetes": {
            "title": "Deploy a Microservice to a Local Kubernetes Cluster",
            "description": "Use Minikube to deploy a containerized service with a Deployment, Service, and ConfigMap, then add a HorizontalPodAutoscaler.",
            "tech_stack": ["Kubernetes", "Docker", "Helm"],
            "difficulty": "Intermediate",
            "estimated_time": "1-2 weeks",
        },
        "aws": {
            "title": "Deploy a Serverless API on AWS",
            "description": "Build a small API using AWS Lambda + API Gateway + DynamoDB, with infrastructure defined in Terraform.",
            "tech_stack": ["AWS Lambda", "API Gateway", "DynamoDB", "Terraform"],
            "difficulty": "Intermediate",
            "estimated_time": "1-2 weeks",
        },
        "machine learning": {
            "title": "End-to-End ML Pipeline with Model Monitoring",
            "description": "Train a classifier on a public dataset, serve it via FastAPI, and track prediction drift with a simple dashboard.",
            "tech_stack": ["scikit-learn", "FastAPI", "MLflow"],
            "difficulty": "Intermediate",
            "estimated_time": "2 weeks",
        },
        "rag": {
            "title": "Retrieval-Augmented Q&A Bot Over Your Own Docs",
            "description": "Build a RAG pipeline that chunks/embeds a document set and answers questions with citations, exactly like this project's matching engine.",
            "tech_stack": ["LangChain", "Embeddings", "Vector DB", "FastAPI"],
            "difficulty": "Intermediate",
            "estimated_time": "1-2 weeks",
        },
    }
    soft_skills = {"communication", "leadership", "teamwork", "problem solving",
                    "project management", "mentoring", "collaboration",
                    "time management", "critical thinking", "adaptability"}

    def generic_template(skill: str) -> dict:
        if skill in soft_skills:
            return {
                "title": f"Lead a Small Open-Source Initiative to Demonstrate {skill.title()}",
                "description": (
                    f"{skill.title()} is hard to show through code alone -- demonstrate it by "
                    f"leading a small group project: open an RFC, coordinate 2-3 contributors on "
                    f"a shared repo, run weekly check-ins, and write up the outcome."
                ),
                "tech_stack": ["GitHub Projects", "Documentation"],
                "difficulty": "Beginner",
                "estimated_time": "2-4 weeks (ongoing)",
            }
        return {
            "title": f"Mini Project Demonstrating {skill.title()}",
            "description": f"Build a small, focused project (CLI tool, API, or script) that directly applies {skill} to a real problem, and document it thoroughly in a README.",
            "tech_stack": [skill],
            "difficulty": "Beginner",
            "estimated_time": "3-5 days",
        }

    projects = []
    for skill in missing_names[:5]:
        t = templates.get(skill, generic_template(skill))
        projects.append({
            "title": t["title"],
            "skills_demonstrated": [skill],
            "description": t["description"],
            "tech_stack": t["tech_stack"],
            "difficulty": t["difficulty"],
            "estimated_time": t["estimated_time"],
            "cv_bullet": f"Built a project applying {skill} to solve a real-world problem, demonstrating hands-on proficiency beyond coursework.",
        })
    return projects or [{
        "title": "Polish an Existing Project's Documentation & Tests",
        "skills_demonstrated": ["communication", "testing"],
        "description": "No major skill gaps detected -- strengthen your portfolio by adding tests, CI, and a clear README to an existing project.",
        "tech_stack": ["pytest", "GitHub Actions"],
        "difficulty": "Beginner",
        "estimated_time": "2-3 days",
        "cv_bullet": "Improved test coverage and documentation for an existing project, raising code quality and maintainability.",
    }]
