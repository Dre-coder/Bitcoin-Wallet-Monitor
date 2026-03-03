"""
Wallet routes.
Handles wallet creation, balance, and transaction endpoints.
"""

from typing import List
from fastapi import APIRouter, HTTPException

from app.models.transaction import (
    WalletCreate,
    WalletCreateResponse,
    TransactionList,
    FraudAlert,
)
from app.controllers.wallet_controller import WalletController
from app.services.bitnob import BitnobClient
from app.utils.fraud_detection import FraudDetector
from app.exceptions import (
    BitnobAPIException,
    ValidationException,
    WalletNotFoundException,
    InvalidWalletIdException,
    ServiceUnavailableException,
)

router = APIRouter(prefix="/wallet", tags=["Wallet"])

# Initialize controller with dependencies
bitnob_client = BitnobClient()
fraud_detector = FraudDetector()
controller = WalletController(bitnob_client, fraud_detector)


@router.post(
    "/create",
    response_model=WalletCreateResponse,
    summary="Create a new Bitcoin wallet"
)
async def create_wallet(request: WalletCreate) -> WalletCreateResponse:
    """Create a new Bitcoin wallet."""
    try:
        return await controller.create_wallet(request)
    except BitnobAPIException as e:
        raise HTTPException(
            status_code=503,
            detail="Failed to create wallet. Bitnob service may be unavailable."
        )
    except ValidationException as e:
        raise HTTPException(
            status_code=400,
            detail=e.message
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Internal server error while creating wallet"
        )


@router.get(
    "/{wallet_id}/transactions",
    response_model=TransactionList,
    summary="Get wallet transactions"
)
async def get_transactions(wallet_id: str, limit: int = 50) -> TransactionList:
    """Get transaction history for a wallet."""
    try:
        return await controller.get_wallet_transactions(wallet_id, limit)
    except InvalidWalletIdException:
        raise HTTPException(status_code=400, detail="Invalid wallet_id format")
    except WalletNotFoundException:
        raise HTTPException(status_code=404, detail="Wallet not found")
    except BitnobAPIException:
        raise HTTPException(status_code=503, detail="Service unavailable")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get(
    "/{wallet_id}/alerts",
    response_model=List[FraudAlert],
    summary="Get fraud alerts for wallet"
)
async def get_wallet_alerts(wallet_id: str) -> List[FraudAlert]:
    """Get fraud alerts for a wallet."""
    try:
        return await controller.get_wallet_alerts(wallet_id)
    except InvalidWalletIdException:
        raise HTTPException(status_code=400, detail="Invalid wallet_id format")
    except WalletNotFoundException:
        raise HTTPException(status_code=404, detail="Wallet not found")
    except BitnobAPIException:
        raise HTTPException(status_code=503, detail="Service unavailable")
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
