from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import (
    ALLOWED_ORIGINS,
    APP_NAME,
    APP_VERSION,
    RESUME_STORAGE_DIR,
    validate_security_settings,
)
from app.services.career_knowledge import load_career_knowledge
from app.services.vector_store import VectorStoreError

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    validate_security_settings()
    RESUME_STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    try:
        load_career_knowledge()
    except VectorStoreError as exc:
        # Non-fatal so API still starts cleanly when offline or embedding cache is absent.
        logger.warning("Career knowledge preload skipped: %s", exc)
    yield


app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="SkillBridge AI — Industry-Academia Intelligence Platform.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(api_router)


@app.get("/")
def root():
    return {
        "message": f"{APP_NAME} API is running!",
        "version": APP_VERSION,
    }
