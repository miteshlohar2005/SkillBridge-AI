from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text


def _alembic_config(db_url: str) -> Config:
    backend_dir = Path(__file__).resolve().parents[2]
    cfg = Config(str(backend_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_dir / "alembic"))
    cfg.set_main_option("sqlalchemy.url", db_url)
    return cfg


def test_alembic_upgrade_downgrade_roundtrip(tmp_path: Path, monkeypatch):
    db_path = tmp_path / "alembic_roundtrip.db"
    db_url = f"sqlite:///{db_path}"
    monkeypatch.setattr("app.core.config.DATABASE_URL", db_url)

    cfg = _alembic_config(db_url)
    command.upgrade(cfg, "head")

    engine = create_engine(db_url)
    inspector = inspect(engine)
    assert {"users", "resumes", "jobs", "alembic_version"} <= set(inspector.get_table_names())
    user_cols = {col["name"] for col in inspector.get_columns("users")}
    assert {"role", "approval_status", "created_at", "updated_at"} <= user_cols
    job_cols = {col["name"] for col in inspector.get_columns("jobs")}
    assert {"created_by", "created_at"} <= job_cols
    engine.dispose()

    command.downgrade(cfg, "base")

    engine = create_engine(db_url)
    inspector = inspect(engine)
    assert set(inspector.get_table_names()) <= {"alembic_version"}
    engine.dispose()

    command.upgrade(cfg, "head")


def test_alembic_preserves_and_migrates_existing_records(tmp_path: Path, monkeypatch):
    db_path = tmp_path / "alembic_preserve.db"
    db_url = f"sqlite:///{db_path}"
    monkeypatch.setattr("app.core.config.DATABASE_URL", db_url)

    cfg = _alembic_config(db_url)
    # Start at pre-Phase-1 head
    command.upgrade(cfg, "6f3a3191fd44")

    engine = create_engine(db_url)
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO users (id, full_name, email, password, is_active) "
                "VALUES (1, 'Legacy User', 'legacy@example.com', 'hashedpw', 1)"
            )
        )
        conn.execute(
            text(
                "INSERT INTO resumes (id, user_id, original_filename, stored_filename, "
                "file_path, file_type, status, created_at, extracted_text) "
                "VALUES (1, 1, 'cv.pdf', 'abc_cv.pdf', 'storage/resumes/abc_cv.pdf', "
                "'application/pdf', 'Processed', '2026-08-15', 'Python SQL')"
            )
        )
    engine.dispose()

    # Upgrade to Phase 1 head
    command.upgrade(cfg, "head")

    engine = create_engine(db_url)
    with engine.connect() as conn:
        user_row = conn.execute(
            text("SELECT email, role, approval_status FROM users WHERE id = 1")
        ).fetchone()
        assert user_row == ("legacy@example.com", "student", "approved")

        resume_row = conn.execute(
            text("SELECT status, original_filename FROM resumes WHERE id = 1")
        ).fetchone()
        assert resume_row == ("processed", "cv.pdf")
    engine.dispose()
