"""
Health and configuration routes.
"""

from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["Health"])

settings = get_settings()


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@router.get("/config")
async def get_config() -> dict:
    """Get public configuration."""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "transaction_amount_threshold": settings.TRANSACTION_AMOUNT_THRESHOLD,
        "transaction_rate_limit": settings.TRANSACTION_RATE_LIMIT,
    }
