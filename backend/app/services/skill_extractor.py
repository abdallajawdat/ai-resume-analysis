"""Rule-based skill/keyword extraction.

This works in BOTH AI modes (OpenAI mode uses it as a transparent baseline
that the LLM explanations are layered on top of -- the scoring itself never
depends solely on an LLM's opinion, per the project requirements).
"""

import re

# A reasonably broad tech/soft-skill dictionary. Easy to extend.
SKILL_DICTIONARY = {
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "rust", "sql", "r", "matlab", "kotlin", "swift", "php", "scala",
    # Web / frameworks
    "react", "vue", "angular", "node.js", "nodejs", "express", "django",
    "flask", "fastapi", "next.js", "nextjs", "spring", "spring boot",
    "tailwind", "bootstrap", "graphql", "rest api", "rest", "html", "css",
    # Data / AI
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "pandas",
    "numpy", "opencv", "transformers", "llm", "large language models",
    "rag", "retrieval augmented generation", "embeddings", "huggingface",
    "openai api", "langchain", "data analysis", "data science",
    "statistics", "a/b testing",
    # Databases / infra
    "postgresql", "postgres", "mysql", "mongodb", "redis", "sqlite",
    "elasticsearch", "docker", "kubernetes", "aws", "azure", "gcp",
    "terraform", "ci/cd", "jenkins", "github actions", "linux", "git",
    "microservices", "kafka", "rabbitmq",
    # Tools / platforms
    "jira", "figma", "tableau", "power bi", "excel", "agile", "scrum",
    # Soft skills
    "communication", "leadership", "teamwork", "problem solving",
    "project management", "mentoring", "collaboration", "time management",
    "critical thinking", "adaptability",
}

# Normalize dictionary into a regex-friendly lookup (longest-first to match phrases before words)
_SORTED_SKILLS = sorted(SKILL_DICTIONARY, key=len, reverse=True)


def _find_skills(text: str) -> set[str]:
    text_lower = text.lower()
    found = set()
    for skill in _SORTED_SKILLS:
        # word-boundary-ish match, tolerant of punctuation like "node.js"
        pattern = re.escape(skill)
        if re.search(rf"(?<![a-z0-9]){pattern}(?![a-z0-9])", text_lower):
            found.add(skill)
    return found


def extract_required_skills(jd_text: str) -> set[str]:
    """Skills mentioned in the job description (the 'requirements')."""
    return _find_skills(jd_text)


def extract_resume_skills(resume_text: str) -> set[str]:
    """Skills mentioned in the resume."""
    return _find_skills(resume_text)


def classify_skill_gap(required: set[str], present: set[str], resume_text: str):
    """
    Splits required skills into present / partial / missing.
    'Partial' = skill word appears in a related/weaker form in resume context
    (simple heuristic: appears in a list of "familiar with" type phrases).
    """
    present_skills = sorted(required & present)
    missing_skills = sorted(required - present)

    partial_markers = ["familiar with", "exposure to", "basic knowledge of", "some experience"]
    partial = []
    final_missing = []
    resume_lower = resume_text.lower()

    for skill in missing_skills:
        is_partial = any(
            marker in resume_lower and skill in resume_lower for marker in partial_markers
        )
        if is_partial:
            partial.append(skill)
        else:
            final_missing.append(skill)

    return present_skills, partial, final_missing


def priority_for_skill(skill: str, jd_text: str) -> str:
    """Heuristic priority: how prominently/often a skill is mentioned in the JD."""
    count = jd_text.lower().count(skill.lower())
    early_mention = jd_text.lower()[: len(jd_text) // 3].count(skill.lower()) > 0

    if count >= 2 or early_mention:
        return "High"
    if count == 1:
        return "Medium"
    return "Low"
