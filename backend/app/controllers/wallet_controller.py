"""
Wallet controller.
Handles wallet-related business logic (create, balance, transactions).
"""

import logging
from typing import List

from app.services.bitnob import BitnobClient
from app.models.transaction import (
    WalletCreate,
    WalletCreateResponse,
    TransactionList,
    FraudAlert,
)
from app.utils.fraud_detection import FraudDetector
from app.exceptions import (
    BitnobAPIException,
    ValidationException,
    WalletNotFoundException,
    InvalidWalletIdException,
)

logger = logging.getLogger(__name__)


class WalletController:
    """Controller for wallet operations."""

    def __init__(self, bitnob_client: BitnobClient, fraud_detector: FraudDetector):
        """Initialize controller with dependencies."""
        self.bitnob_client = bitnob_client
        self.fraud_detector = fraud_detector

    async def create_wallet(self, request: WalletCreate) -> WalletCreateResponse:
        """Create a new Bitcoin wallet."""
        try:
            wallet = await self.bitnob_client.create_wallet(label=request.label)
            logger.info(f"Wallet created: {wallet['wallet_id']}")
            return WalletCreateResponse(
                wallet_id=wallet["wallet_id"],
                address=wallet["address"]
            )
        except BitnobAPIException as e:
            logger.error(f"Bitnob API error: {e.message}", exc_info=True)
            raise
        except ValidationException as e:
            logger.warning(f"Validation error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating wallet: {str(e)}", exc_info=True)
            raise

    async def get_wallet_transactions(self, wallet_id: str, limit: int = 50) -> TransactionList:
        """Get transaction history for a wallet."""
        try:
            if not wallet_id or len(wallet_id) < 3:
                raise InvalidWalletIdException(wallet_id, "Wallet ID too short")

            tx_data = await self.bitnob_client.get_wallet_transactions(
                wallet_id=wallet_id, limit=limit
            )
            
            return TransactionList(
                wallet_id=wallet_id,
                transactions=tx_data["transactions"],
                total_count=tx_data["total_count"]
            )

        except (WalletNotFoundException, InvalidWalletIdException):
            raise
        except BitnobAPIException as e:
            logger.error(f"API error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Error fetching transactions: {str(e)}", exc_info=True)
            raise

    async def get_wallet_alerts(self, wallet_id: str) -> List[FraudAlert]:
        """Get fraud alerts for a wallet."""
        try:
            if not wallet_id or len(wallet_id) < 3:
                raise InvalidWalletIdException(wallet_id, "Wallet ID too short")

            tx_data = await self.bitnob_client.get_wallet_transactions(wallet_id=wallet_id, limit=50)
            transactions = tx_data["transactions"]
            alerts = self.fraud_detector.analyze(wallet_id, transactions)
            
            return alerts

        except (WalletNotFoundException, InvalidWalletIdException):
            raise
        except BitnobAPIException as e:
            logger.error(f"API error: {e.message}")
            raise
        except Exception as e:
            logger.error(f"Error fetching alerts: {str(e)}", exc_info=True)
            raise
