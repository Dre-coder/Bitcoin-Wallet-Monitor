"""
Main FastAPI application.
Entry point for the Bitcoin Wallet Monitor API.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.logging_config import setup_logging, get_logger
from app.middleware import logging_middleware
from app.routes import health, wallet
from app.exceptions import WalletMonitorException

settings = get_settings()
setup_logging(debug=settings.DEBUG)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    logger.info(
        f"Starting {settings.APP_NAME} v{settings.APP_VERSION}",
        extra={"event": "app_startup", "debug_mode": settings.DEBUG},
    )
    yield
    logger.info(
        f"Shutting down {settings.APP_NAME}",
        extra={"event": "app_shutdown"},
    )


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Bitcoin wallet monitoring with fraud detection",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom logging middleware
app.middleware("http")(logging_middleware)

# Include routers
app.include_router(health.router)
app.include_router(wallet.router)


# Exception handlers

@app.exception_handler(WalletMonitorException)
async def wallet_monitor_exception_handler(request: Request, exc: WalletMonitorException):
    """Handle application-specific exceptions."""
    status_code = 500
    
    if exc.error_code == "WALLET_NOT_FOUND":
        status_code = 404
    elif exc.error_code in ["INVALID_WALLET_ID", "VALIDATION_ERROR"]:
        status_code = 400
    elif exc.error_code == "SERVICE_UNAVAILABLE":
        status_code = 503
    elif exc.error_code == "BITNOB_API_ERROR":
        status_code = 503
    
    logger.error(
        f"Application exception: {exc.message}",
        extra={
            "error_code": exc.error_code,
            "status_code": status_code,
            "path": str(request.url),
        },
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=status_code,
        content={
            "error": True,
            "error_code": exc.error_code,
            "status_code": status_code,
            "message": exc.message,
            "details": exc.details,
            "path": str(request.url),
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler with consistent response format."""
    logger.warning(
        f"HTTP exception: {exc.detail}",
        extra={
            "status_code": exc.status_code,
            "path": str(request.url),
        },
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": True,
            "status_code": exc.status_code,
            "message": exc.detail,
            "path": str(request.url),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler for unexpected errors."""
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "path": str(request.url),
            "exception_type": type(exc).__name__,
        },
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": True,
            "error_code": "INTERNAL_SERVER_ERROR",
            "status_code": 500,
            "message": "Internal server error",
            "path": str(request.url),
        },
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
