from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import MAX_RESUME_UPLOAD_BYTES, RESUME_STORAGE_DIR
from app.models.resume import Resume
from app.repositories.resume_repository import ResumeRepository
from app.services.resume_analyzer import extract_basic_info
from app.services.resume_parser import InvalidPDFError, extract_text_from_bytes

_PDF_MAGIC = b"%PDF-"
_CHUNK_SIZE = 64 * 1024


class ResumePayloadTooLargeError(ValueError):
    """Raised when an uploaded resume exceeds MAX_RESUME_UPLOAD_BYTES."""


class ResumeService:
    def __init__(self) -> None:
        self.resume_repository = ResumeRepository()

    def _read_bounded_bytes(self, file: UploadFile) -> bytes:
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = file.file.read(_CHUNK_SIZE)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_RESUME_UPLOAD_BYTES:
                raise ResumePayloadTooLargeError(
                    f"Resume exceeds maximum allowed size of {MAX_RESUME_UPLOAD_BYTES // (1024 * 1024)} MB."
                )
            chunks.append(chunk)
        return b"".join(chunks)

    def _validate_pdf_upload(self, file: UploadFile, content: bytes) -> str:
        raw_name = Path(file.filename or "").name.strip()
        if not raw_name or not raw_name.lower().endswith(".pdf"):
            raise ValueError("Only .pdf files are allowed")

        if not content:
            raise ValueError("Uploaded PDF file is empty")

        if not content.lstrip()[:len(_PDF_MAGIC)] == _PDF_MAGIC:
            raise ValueError("File content is not a valid PDF signature")

        # Validate parseability before persisting to disk
        try:
            extract_text_from_bytes(content)
        except InvalidPDFError as exc:
            raise ValueError(str(exc)) from exc

        return raw_name[:255]

    def upload_resume(
        self,
        db: Session,
        user_id: int,
        file: UploadFile,
    ) -> Resume:
        content = self._read_bounded_bytes(file)
        safe_original_name = self._validate_pdf_upload(file, content)

        storage_dir = RESUME_STORAGE_DIR
        storage_dir.mkdir(parents=True, exist_ok=True)

        stored_filename = f"{uuid4().hex}.pdf"
        file_path = (storage_dir / stored_filename).resolve()
        if file_path.parent != storage_dir.resolve():
            raise ValueError("Invalid storage path")

        file_path.write_bytes(content)
        try:
            extracted_text = extract_text_from_bytes(content)
        except InvalidPDFError as exc:
            file_path.unlink(missing_ok=True)
            raise ValueError(str(exc)) from exc

        resume = Resume(
            user_id=user_id,
            original_filename=safe_original_name,
            stored_filename=stored_filename,
            file_path=stored_filename,
            file_type="application/pdf",
            status="processed",
            extracted_text=extracted_text,
        )

        return self.resume_repository.create(db, resume)

    def get_user_resumes(self, db: Session, user_id: int) -> list[Resume]:
        return self.resume_repository.get_by_user(db, user_id)

    def get_user_resume(self, db: Session, resume_id: int, user_id: int) -> Resume:
        resume = self.resume_repository.get_by_id(db, resume_id, user_id)
        if not resume:
            raise ValueError("Resume not found")
        return resume

    def delete_user_resume(self, db: Session, resume_id: int, user_id: int) -> None:
        resume = self.resume_repository.get_by_id(db, resume_id, user_id)
        if not resume:
            raise ValueError("Resume not found")

        candidate_path = (RESUME_STORAGE_DIR / Path(resume.stored_filename).name).resolve()
        if candidate_path.parent == RESUME_STORAGE_DIR.resolve() and candidate_path.exists():
            candidate_path.unlink()

        self.resume_repository.delete(db, resume)

    def analyze_resume(self, db: Session, resume_id: int, user_id: int) -> dict:
        resume = self.resume_repository.get_by_id(db, resume_id, user_id)
        if not resume:
            raise ValueError("Resume not found")
        if not resume.extracted_text:
            raise ValueError("No text extracted from the resume")

        return extract_basic_info(resume.extracted_text)
