"""
Application entry point.

Responsibilities
----------------
- Create the FastAPI app instance
- Register CORS middleware (Access-Control-Allow-Origin: *)
- Mount routers
- Wire up global exception handlers for consistent error envelopes
- Create DB tables on startup
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from .database import Base, engine
from .routers import profiles_router


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------

def create_app() -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        yield

    app = FastAPI(
        title="Profile Intelligence Service",
        description="Enrich names with gender, age, and nationality data.",
        version="1.0.0",
        lifespan=lifespan,
    )

    # ── CORS ────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ─────────────────────────────────────────────────────────────
    app.include_router(profiles_router)

    # ── Global exception handlers ────────────────────────────────────────────

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request, exc: HTTPException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"status": "error", "message": exc.detail},
        )

    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """
        FastAPI raises RequestValidationError for malformed/missing request data.
        Map to 400 (missing/empty name) or 422 (wrong type).
        """
        errors = exc.errors()
        # Check if any error is a missing field vs a type mismatch
        is_missing = any(e.get("type") in ("missing", "value_error") for e in errors)
        code = status.HTTP_400_BAD_REQUEST if is_missing else status.HTTP_422_UNPROCESSABLE_ENTITY
        messages = "; ".join(
            e.get("msg", "Validation error") for e in errors
        )
        return JSONResponse(
            status_code=code,
            content={"status": "error", "message": messages},
        )

    @app.exception_handler(ValidationError)
    async def pydantic_validation_handler(
        request: Request, exc: ValidationError
    ) -> JSONResponse:
        """Pydantic v2 validation errors that escape route handlers → 422."""
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"status": "error", "message": str(exc.errors(include_url=False))},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Catch-all for unexpected server errors → 500."""
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status": "error", "message": "An unexpected error occurred"},
        )

    return app


# Instantiate once so uvicorn can import it directly
app = create_app()