"""
Main FastAPI application for the recruitment lead generation system.

This module provides the API endpoints and coordinates client lifecycle.
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.clients import get_client_apify, get_client_mindcase
from app.config.logging_config import setup_logging
from app.config.settings import get_settings
from app.database import create_tables
from app.database.db import engine
from app.router.leads_finder import router as leads_finder_router
from app.router.linkedin import router as linkedin_router
from app.router.mindcase_funding import router as mindcase_funding_router
from app.router.mindcase_founders import router as mindcase_founders_router
from app.router.naukri import router as naukri_router
from app.router.workflow import router as workflow_router

settings = get_settings()
logger = setup_logging(settings)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle - create clients on startup, close on shutdown.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting Recruitment Lead Generation API")

    await create_tables()
    logger.info("Database tables created successfully")

    # Create Apify client
    try:
        apify_client = await get_client_apify()
        app.state.apify_client = apify_client
        logger.info("Apify client created successfully")
    except Exception as e:
        logger.error(f"Failed to create Apify client: {e}")
        raise

    # Create Mindcase client
    try:
        mindcase_client = await get_client_mindcase()
        app.state.mindcase_client = mindcase_client
        logger.info("Mindcase client created successfully")
    except Exception as e:
        logger.error(f"Failed to create Mindcase client: {e}")
        raise

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Shutting down application")

    # Close Apify client
    if hasattr(app.state, "apify_client") and hasattr(app.state.apify_client, "close"):
        await app.state.apify_client.close()
        logger.info("Apify client closed")

    # Close Mindcase client
    if hasattr(app.state, "mindcase_client"):
        await app.state.mindcase_client.aclose()
        logger.info("Mindcase client closed")

    await engine.dispose()
    logger.info("Database engine disposed")

    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Recruitment Lead Generation API",
    description="API for scraping leads, jobs, and company data from various sources",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(leads_finder_router)
app.include_router(linkedin_router)
app.include_router(mindcase_funding_router)
app.include_router(mindcase_founders_router)
app.include_router(naukri_router)
app.include_router(workflow_router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Recruitment Lead Generation API",
        "version": "1.0.0",
        "endpoints": {
            "leads_finder": "/leads-finder/find-leads",
            "linkedin": "/linkedin/scrape-jobs",
            "mindcase_funding": "/mindcase/funding-companies",
            "mindcase_founders": "/mindcase/founders",
            "naukri": "/naukri/scrape-jobs",
            "pipeline": "/pipeline/run",
            "latest_pipeline": "/pipeline/latest"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.get("/ui", response_class=HTMLResponse)
async def serve_ui():
    """Serve the frontend UI."""
    html_path = Path(__file__).parent / "index.html"
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read()


