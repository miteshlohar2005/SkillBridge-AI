import os
from pathlib import Path

from dotenv import load_dotenv

base_dir = Path(__file__).resolve().parents[1]
root_dir = base_dir.parent

for env_file in (base_dir / ".env", root_dir / ".env"):
    if env_file.exists():
        load_dotenv(env_file)

APP_NAME = os.getenv("APP_NAME", "SkillBridge AI")
APP_VERSION = os.getenv("APP_VERSION", "1.1.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development").strip().lower()
DEBUG = os.getenv("DEBUG", "False").strip().lower() in {"1", "true", "yes", "on"}
SQLALCHEMY_ECHO = os.getenv("SQLALCHEMY_ECHO", "False").strip().lower() in {"1", "true", "yes", "on"}

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

_WEAK_JWT_SECRETS = {
    "",
    "dev-secret-key",
    "change-me",
    "change-me-to-a-long-random-string",
    "secret",
    "your-secret-key",
}
MIN_JWT_SECRET_LENGTH = 32

JWT_SECRET = os.getenv("JWT_SECRET", "").strip()
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

SERPAPI_KEY = os.getenv("SERPAPI_KEY")
SERPAPI_CACHE_TTL_SECONDS = int(os.getenv("SERPAPI_CACHE_TTL_SECONDS", str(24 * 60 * 60)))

# Resume upload & storage
MAX_RESUME_UPLOAD_BYTES = int(os.getenv("MAX_RESUME_UPLOAD_BYTES", str(5 * 1024 * 1024)))
RESUME_STORAGE_DIR = Path(
    os.getenv("RESUME_STORAGE_DIR", str(root_dir / "storage" / "resumes"))
).resolve()

# Existing ChromaDB RAG settings (preserved for Phase 1; Qdrant migration planned in Phase 3)
CHROMA_DB_DIR = os.getenv("CHROMA_DB_DIR", str(root_dir / "chroma_db"))
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "career_knowledge")
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "3"))

# Auth rate limiting
RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "True").strip().lower() in {"1", "true", "yes", "on"}
AUTH_RATE_LIMIT_MAX_ATTEMPTS = int(os.getenv("AUTH_RATE_LIMIT_MAX_ATTEMPTS", "10"))
AUTH_RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("AUTH_RATE_LIMIT_WINDOW_SECONDS", "60"))

_default_origins = "http://localhost:3000,http://127.0.0.1:3000"
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", _default_origins).split(",")
    if origin.strip()
]


def get_jwt_secret() -> str:
    """Return validated JWT signing secret or fail fast if missing/insecure."""
    secret = os.getenv("JWT_SECRET", JWT_SECRET).strip()
    if secret in _WEAK_JWT_SECRETS or len(secret) < MIN_JWT_SECRET_LENGTH:
        raise RuntimeError(
            "JWT_SECRET must be set to a strong non-placeholder secret of at least 32 characters."
        )
    return secret


def validate_security_settings() -> None:
    """Validate critical runtime security settings at application startup."""
    get_jwt_secret()
    if "*" in ALLOWED_ORIGINS:
        raise RuntimeError("ALLOWED_ORIGINS must not contain wildcard '*' when credentials are enabled.")
