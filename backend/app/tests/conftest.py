import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Configure deterministic, safe test defaults before importing app modules.
_TEST_JWT_SECRET = "test-only-ephemeral-secret-key-minimum-32-chars!"
os.environ["JWT_SECRET"] = _TEST_JWT_SECRET
os.environ["ENVIRONMENT"] = "test"
os.environ["RATE_LIMIT_ENABLED"] = "False"

from app.core import config  # noqa: E402
from app.database.base import Base  # noqa: E402
from app.dependencies.database import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Job, Resume, User  # noqa: E402, F401
from app.services import vector_store  # noqa: E402
from app.utils.rate_limit import auth_rate_limiter  # noqa: E402


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch):
    """Provide an isolated SQLite DB, resume storage dir, and Chroma path per test."""
    db_file = tmp_path / "test_app.db"
    storage_dir = tmp_path / "storage" / "resumes"
    chroma_dir = tmp_path / "chroma_db"

    monkeypatch.setattr(config, "JWT_SECRET", _TEST_JWT_SECRET)
    monkeypatch.setenv("JWT_SECRET", _TEST_JWT_SECRET)
    monkeypatch.setattr(config, "RESUME_STORAGE_DIR", storage_dir)
    monkeypatch.setattr("app.services.resume_service.RESUME_STORAGE_DIR", storage_dir)
    monkeypatch.setattr("app.main.RESUME_STORAGE_DIR", storage_dir)
    monkeypatch.setattr(config, "CHROMA_DB_DIR", str(chroma_dir))
    monkeypatch.setattr(vector_store, "CHROMA_DB_DIR", str(chroma_dir))
    vector_store.reset_vector_store_cache()
    auth_rate_limiter.reset()

    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    yield {
        "engine": engine,
        "SessionLocal": TestingSessionLocal,
        "db_file": db_file,
        "storage_dir": storage_dir,
        "chroma_dir": chroma_dir,
    }
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture()
def db_session(isolated_env):
    session = isolated_env["SessionLocal"]()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(isolated_env):
    return TestClient(app)
