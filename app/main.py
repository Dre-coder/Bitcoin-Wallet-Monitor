import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.logging_config import setup_logging, get_logger, ContextFilter
from app.models.transaction import (
    WalletCreate,
    WalletCreateResponse,
    WalletBalance,
    TransactionList,
    FraudAlert
)
from app.services.bitnob import BitnobClient
from app.utils.fraud_detection import FraudDetector
from app.exceptions import (
    WalletMonitorException,
    BitnobAPIException,
    WalletNotFoundException,
    InvalidWalletIdException,
    ValidationException,
    ServiceUnavailableException,
)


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


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Bitcoin wallet monitoring with fraud detection",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware for request logging and context
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Log requests with unique request ID."""
    request_id = str(uuid.uuid4())[:8]
    ContextFilter.set_context(request_id=request_id)
    start_time = time.time()
    
    logger.info(
        f"{request.method} {request.url.path}",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown",
        },
    )
    
    try:
        response = await call_next(request)
    except Exception as e:
        logger.error(
            f"Request failed: {str(e)}",
            extra={"request_id": request_id},
            exc_info=True,
        )
        raise
    finally:
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            f"{request.method} {request.url.path} - {response.status_code}",
            extra={
                "request_id": request_id,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        ContextFilter.clear_context()
    return response


try:
    bitnob_client = BitnobClient()
    logger.info("Bitnob API client initialized successfully")
except ValueError as e:
    logger.critical(f"Failed to initialize Bitnob client: {str(e)}", exc_info=True)
    raise

fraud_detector = FraudDetector()


# Health and configuration endpoints

@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/config", tags=["Config"])
async def get_config() -> dict:
    """Get public configuration."""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "transaction_amount_threshold": settings.TRANSACTION_AMOUNT_THRESHOLD,
        "transaction_rate_limit": settings.TRANSACTION_RATE_LIMIT,
    }


# Wallet management endpoints

@app.post(
    "/wallet/create",
    response_model=WalletCreateResponse,
    tags=["Wallet"],
    summary="Create a new Bitcoin wallet"
)
async def create_wallet(request: WalletCreate) -> WalletCreateResponse:
    """Create a new Bitcoin wallet."""
    try:
        wallet = await bitnob_client.create_wallet(label=request.label)
        logger.info(f"Wallet created: {wallet['wallet_id']}")
        return WalletCreateResponse(
            wallet_id=wallet["wallet_id"],
            address=wallet["address"]
        )
        
    except BitnobAPIException as e:
        logger.error(
            f"Bitnob API error during wallet creation: {e.message}",
            extra={"error_code": e.error_code},
            exc_info=True,
        )
        raise HTTPException(
            status_code=503,
            detail="Failed to create wallet. Bitnob service may be unavailable."
        )
    except ValidationException as e:
        logger.warning(
            f"Validation error: {e.message}",
            extra={"error_code": e.error_code},
        )
        raise HTTPException(
            status_code=400,
            detail=e.message
        )
    except Exception as e:
        logger.error(
            f"Unexpected error creating wallet: {str(e)}",
            exc_info=True,
        )
        raise HTTPException(
            status_code=500,
            detail="Internal server error while creating wallet"
        )


# Fraud detection endpoints

@app.get(
    "/wallet/{wallet_id}/alerts",
    response_model=List[FraudAlert],
    tags=["Fraud Detection"],
    summary="Get fraud alerts for wallet"
)
async def get_wallet_alerts(wallet_id: str) -> List[FraudAlert]:
    """Get fraud alerts for wallet."""
    if not wallet_id or len(wallet_id) < 3:
        raise HTTPException(status_code=400, detail="Invalid wallet_id format")

    try:
        tx_data = await bitnob_client.get_wallet_transactions(wallet_id=wallet_id, limit=50)
        transactions = tx_data["transactions"]
        alerts = fraud_detector.analyze(wallet_id, transactions)
        
        return alerts

    except WalletNotFoundException as e:
        logger.warning(f"Wallet not found: {e.message}")
        raise HTTPException(status_code=404, detail="Wallet not found")
    except BitnobAPIException as e:
        logger.error(f"API error: {e.message}")
        raise HTTPException(status_code=503, detail="Service unavailable")
    except Exception as e:
        logger.error(f"Error fetching alerts: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Exception handlers

@app.exception_handler(WalletMonitorException)
async def wallet_monitor_exception_handler(request: Request, exc: WalletMonitorException):
    """Handle application-specific exceptions."""
    status_code = 500
    
    if isinstance(exc, WalletNotFoundException):
        status_code = 404
    elif isinstance(exc, InvalidWalletIdException):
        status_code = 400
    elif isinstance(exc, ValidationException):
        status_code = 400
    elif isinstance(exc, ServiceUnavailableException):
        status_code = 503
    elif isinstance(exc, BitnobAPIException):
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

