import logging
from pathlib import Path

import chromadb

from app.core.config import CHROMA_COLLECTION_NAME, CHROMA_DB_DIR

logger = logging.getLogger(__name__)


class VectorStoreError(RuntimeError):
    """Raised when ChromaDB operations fail."""


_client = None
_collection = None


def get_collection():
    """Lazily initialize and return the ChromaDB persistent collection."""
    global _client, _collection
    if _collection is not None:
        return _collection

    try:
        Path(CHROMA_DB_DIR).mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        _collection = _client.get_or_create_collection(name=CHROMA_COLLECTION_NAME)
        return _collection
    except Exception as exc:
        logger.error("Failed to initialize ChromaDB at %s: %s", CHROMA_DB_DIR, exc)
        raise VectorStoreError("Vector store initialization failed.") from exc


def reset_vector_store_cache() -> None:
    """Reset cached client/collection references (primarily for testing)."""
    global _client, _collection
    _client = None
    _collection = None


def get_existing_ids(document_ids: list[str]) -> set[str]:
    """Return subset of document_ids already stored in the collection."""
    if not document_ids:
        return set()
    try:
        collection = get_collection()
        result = collection.get(ids=document_ids, include=[])
        return set(result.get("ids") or [])
    except VectorStoreError:
        raise
    except Exception as exc:
        logger.warning("ChromaDB get_existing_ids failed: %s", exc)
        raise VectorStoreError("Vector store lookup failed.") from exc


def add_document(
    document_id: str,
    text: str,
    metadata: dict | None = None,
) -> None:
    try:
        collection = get_collection()
        collection.upsert(
            ids=[document_id],
            documents=[text],
            metadatas=[metadata or {}],
        )
    except VectorStoreError:
        raise
    except Exception as exc:
        logger.error("ChromaDB upsert failed for %s: %s", document_id, exc)
        raise VectorStoreError("Failed to index document in vector store.") from exc


def search_documents(query: str, n_results: int = 3) -> dict:
    try:
        collection = get_collection()
        return collection.query(
            query_texts=[query],
            n_results=n_results,
        )
    except VectorStoreError:
        raise
    except Exception as exc:
        logger.error("ChromaDB query failed: %s", exc)
        raise VectorStoreError("Vector store query failed.") from exc
