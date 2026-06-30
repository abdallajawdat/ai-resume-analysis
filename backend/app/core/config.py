import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Central app configuration, all overridable via .env"""

    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql://postgres:postgres@db:5432/resume_matcher"
    )

    # AI Provider
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY") or None
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_EMBEDDING_MODEL: str = os.getenv(
        "OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"
    )

    # CORS
    FRONTEND_ORIGIN: str = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

    @property
    def AI_MODE(self) -> str:
        """'openai' if a key is configured, otherwise 'local' (rule-based + TF-IDF)."""
        return "openai" if self.OPENAI_API_KEY else "local"


settings = Settings()
