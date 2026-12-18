"""LexiPulse FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.config import get_settings
from app.database import Base, engine, get_db
from app.middleware.errors import register_exception_handlers
from app.middleware.security import RateLimitMiddleware, SecurityHeadersMiddleware
from app.models import Antonym, ApiCache, Definition, Meaning, SearchHistory, Synonym, User, Word  # noqa: F401
from app.routers import admin, auth, history, words
from app.utils.response import success_response


@asynccontextmanager
async def lifespan(_: FastAPI):
    settings = get_settings()
    if settings.environment == "development" and settings.resolved_database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="LexiPulse – Dictionary and Pronunciation Platform REST API",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RateLimitMiddleware, requests_per_minute=settings.rate_limit_per_minute)

    register_exception_handlers(app)

    @app.get("/health", tags=["System"])
    def health_check(db: Session = Depends(get_db)):
        db.execute(text("SELECT 1"))
        return success_response(
            data={"status": "healthy", "service": settings.app_name},
            message="Service is healthy",
        )

    app.include_router(auth.router, prefix=settings.api_v1_prefix)
    app.include_router(words.router, prefix=settings.api_v1_prefix)
    app.include_router(history.router, prefix=settings.api_v1_prefix)
    app.include_router(admin.router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
