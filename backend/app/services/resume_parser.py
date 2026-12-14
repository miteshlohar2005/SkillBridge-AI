from pathlib import Path

import pymupdf as fitz


class InvalidPDFError(ValueError):
    """Raised when a PDF cannot be opened, is encrypted, or contains no extractable text."""


def _extract_from_document(document: fitz.Document) -> str:
    if document.is_encrypted:
        raise InvalidPDFError("Password-protected or encrypted PDFs are not supported")

    text = "".join(page.get_text() for page in document).strip()
    if not text:
        raise InvalidPDFError("PDF contains no selectable text (scanned image PDFs are not supported yet)")
    return text


def extract_text(file_path: str) -> str:
    """Extract text from a PDF file on disk using PyMuPDF."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    try:
        with fitz.open(str(path)) as document:
            return _extract_from_document(document)
    except InvalidPDFError:
        raise
    except Exception as exc:
        raise InvalidPDFError("Invalid or corrupted PDF file") from exc


def extract_text_from_bytes(content: bytes) -> str:
    """Extract text from in-memory PDF bytes using PyMuPDF."""
    try:
        with fitz.open(stream=content, filetype="pdf") as document:
            return _extract_from_document(document)
    except InvalidPDFError:
        raise
    except Exception as exc:
        raise InvalidPDFError("Invalid or corrupted PDF file") from exc
