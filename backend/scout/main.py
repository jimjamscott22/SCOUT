"""FastAPI application entry point."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import scout.sources.footprint  # noqa: F401 — registers footprint source plugins
import scout.sources.threat  # noqa: F401 — registers threat source plugins
from scout.api.routes_health import router as health_router
from scout.api.routes_investigate import router as investigate_router
from scout.api.routes_sources import router as sources_router

app = FastAPI(title="SCOUT", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(sources_router)
app.include_router(investigate_router)


def _mount_frontend(application: FastAPI, dist: Path) -> None:
    index = dist / "index.html"
    assets = dist / "assets"
    if not index.is_file() or not assets.is_dir():
        return

    application.mount("/assets", StaticFiles(directory=assets), name="assets")

    @application.get("/", include_in_schema=False)
    def frontend() -> FileResponse:
        return FileResponse(index, headers={"Cache-Control": "no-cache"})


_package = Path(__file__).resolve().parent
_dist = _package / "dist"
if _package.parent.name == "backend":
    _dist = _package.parent.parent / "frontend" / "dist"
_mount_frontend(app, _dist)
