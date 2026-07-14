from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database.schema import create_table
from services import retriever_cache
from services.indexer import configure_models
from services.middleware import AuthRateLimitMiddleware, SecurityHeadersMiddleware
from core.logging_config import get_logger

from routes import auth, chat, session, departments, documents, admin

logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("startup", extra={"env": settings.ENV})
    create_table()
    configure_models()
    retriever_cache.init_reranker()
    _bootstrap_initial_super_admin()
    yield
    logger.info("shutdown")

def _bootstrap_initial_super_admin() -> None:
    if not (settings.INITIAL_SUPER_ADMIN_EMAIL and settings.INITIAL_SUPER_ADMIN_PASSWORD):
        return
    import bcrypt
    from database.operations import ensure_super_admin

    password_hash = bcrypt.hashpw(settings.INITIAL_SUPER_ADMIN_PASSWORD.encode(), bcrypt.gensalt(12)).decode()
    action = ensure_super_admin(settings.INITIAL_SUPER_ADMIN_NAME, settings.INITIAL_SUPER_ADMIN_EMAIL, password_hash)
    logger.info(
        "initial_super_admin_bootstrapped",
        extra={"email": settings.INITIAL_SUPER_ADMIN_EMAIL, "action": action},
    )

app = FastAPI(
    title=settings.APP_NAME,
    description="Government AI Knowledge Platform - RAG-backed citizen services assistant.",
    version="0.2.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(AuthRateLimitMiddleware)

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(session.router)
app.include_router(departments.router)
app.include_router(documents.router)
app.include_router(admin.router)

@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.ENV}
