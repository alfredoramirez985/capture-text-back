"""FastAPI application factory."""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.adapters.api.v1.router import api_v1_router
from app.infrastructure.config.settings import settings
from app.infrastructure.database.models import Base
from app.infrastructure.database.session import engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application startup / shutdown lifecycle."""
    # Create all tables on startup (use Alembic in production instead)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as exc:
        import logging
        logging.getLogger(__name__).warning(
            "Could not connect to the database on startup: %s. "
            "API docs are still available, but endpoints requiring DB will fail.",
            exc,
        )
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "## Clean Architecture FastAPI\n\n"
            "This API follows **Clean Architecture** principles:\n\n"
            "- **Core** — pure domain entities and repository interfaces\n"
            "- **Use Cases** — application business rules\n"
            "- **Adapters** — FastAPI routers + SQLAlchemy repositories\n"
            "- **Infrastructure** — database, configuration, security\n\n"
            "### Authentication\n"
            "JWT-based authentication using **HS256** signed tokens.\n\n"
            "1. **POST** `/api/v1/auth/register` — create an account\n"
            "2. **POST** `/api/v1/auth/login` — get `access_token` + `refresh_token`\n"
            "3. Send `Authorization: Bearer <access_token>` on protected routes."
        ),
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
        contact={
            "name": "Development Team",
            "email": "dev@example.com",
        },
        license_info={
            "name": "MIT",
            "url": "https://opensource.org/licenses/MIT",
        },
    )

    # ── CORS ──────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────────────
    app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)

    # ── Root redirect ─────────────────────────────────────────────────────
    @app.get("/", include_in_schema=False)
    async def root() -> RedirectResponse:
        return RedirectResponse(url="/docs")

    # ── Health check ──────────────────────────────────────────────────────
    @app.get("/health", tags=["Health"], summary="Health check")
    async def health() -> dict[str, str]:
        return {"status": "ok", "version": settings.APP_VERSION}

    return app


app = create_app()
