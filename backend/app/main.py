
import logging

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from backend.app.database.session import engine
from backend.app.api.logs import router as logs_router
from backend.app.api.ai import router as ai_router
from backend.app.api.incidents import router as incidents_router
from backend.app.api.analytics import router as analytics_router


# Logging configuration
logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# FastAPI application
app = FastAPI(
    title="SentinelAI",
    description="Intelligent Incident Detection and Resolution Platform",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(logs_router)
app.include_router(ai_router)
app.include_router(incidents_router)
app.include_router(analytics_router)


# Root endpoint
@app.get("/")
def home():
    return {
        "project": "SentinelAI",
        "status": "running",
        "message": "Welcome to SentinelAI"
    }


# Application health check
@app.get("/health")
def health_check():
    return {
        "application": "SentinelAI",
        "status": "healthy"
    }


# Database health check
@app.get("/db-health")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "healthy"
        }

    except Exception:
        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "database": "disconnected",
                "status": "unhealthy",
                "message": "Database connection is unavailable."
            }
        )
