from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from restaurant_rec.config import load_config, resolve_path
from restaurant_rec.phases.phase2.catalog_loader import load_catalog
from restaurant_rec.phases.phase4.routes import discovery, recommend

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Load config and catalog on startup
    config = load_config()
    app.state.config = config
    
    catalog_path = resolve_path(config, "processed_catalog")
    logger.info("Loading catalog from %s", catalog_path)
    try:
        catalog = load_catalog(catalog_path)
        app.state.catalog = catalog
        logger.info("Catalog loaded: %d rows", len(catalog))
    except Exception as e:
        logger.error("Failed to load catalog. Ensure Phase 1 ingestion is complete: %s", e)
        raise e
        
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Restaurant Recommendation API",
        version="1.0.0",
        lifespan=lifespan,
    )
    
    initial_config = load_config()
    
    if initial_config.api.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=initial_config.api.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
    @app.get("/health", tags=["System"])
    def health_check() -> dict[str, bool | str]:
        catalog_loaded = hasattr(app.state, "catalog") and app.state.catalog is not None
        return {"status": "ok", "catalog_loaded": catalog_loaded}

    app.include_router(discovery.router)
    app.include_router(recommend.router)
    
    app.mount("/static", StaticFiles(directory="web/static"), name="static")

    @app.get("/", tags=["System"])
    def read_index() -> FileResponse:
        return FileResponse("web/index.html")
        
    return app
