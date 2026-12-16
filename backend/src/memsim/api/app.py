"""FastAPI application factory for MemSim backend."""

from __future__ import annotations

from collections.abc import Sequence

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from memsim import __version__ as memsim_version
from .routes import router

DEFAULT_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
)


def create_app(cors_origins: Sequence[str] | None = None) -> FastAPI:
    """Create and configure the MemSim FastAPI application."""
    application = FastAPI(
        title="MemSim API",
        version=memsim_version,
        description=(
            "Reproducible computational cognitive science backend for comparing "
            "boosting, chunking, and offloading accounts of WM-LTM interaction."
        ),
    )

    allowed_origins = list(cors_origins) if cors_origins is not None else list(DEFAULT_CORS_ORIGINS)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.include_router(router)
    return application


app = create_app()
