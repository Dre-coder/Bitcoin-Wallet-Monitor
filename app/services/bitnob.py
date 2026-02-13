"""
Bitnob API service client.
Handles all interactions with the Bitnob Bitcoin API (sandbox).
Implements proper error handling, timeouts, and retry logic.
"""

import logging
from typing import Dict, Any, Optional
import httpx
from httpx import HTTPError, ConnectError, TimeoutException

from app.config import get_settings
from app.models.transaction import TransactionResponse, TransactionStatus, TransactionType
from app.exceptions import (
    BitnobAPIException,
    WalletNotFoundException,
    InvalidWalletIdException,
    TransactionFetchException,
    BalanceFetchException,
    WalletCreationException,
    TimeoutException as AppTimeoutException,
    ServiceUnavailableException,
)
from datetime import datetime

logger = logging.getLogger(__name__)
settings = get_settings()


class BitnobClient:
    """Bitnob API client for Bitcoin wallet operations."""

    def __init__(self):
        """Initialize Bitnob API client with configuration."""
        self.base_url = settings.BITNOB_BASE_URL
        self.api_key = settings.BITNOB_API_KEY
        self.timeout = settings.REQUEST_TIMEOUT
        self.max_retries = settings.MAX_RETRIES

        if not settings.validate_api_key(self.api_key):
            raise ValueError(
                "Invalid or missing BITNOB_API_KEY. "
                "Please configure the environment variable."
            )

        logger.info(
            f"BitnobClient initialized",
            extra={
                "base_url": self.base_url,
                "timeout": self.timeout,
                "max_retries": self.max_retries,
            },
        )

    def _get_headers(self) -> Dict[str, str]:
        """Build HTTP request headers with authentication."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Bitcoin-Wallet-Monitor/1.0"
        }

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make HTTP request to Bitnob API with retry logic."""
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()

        logger.debug(
            f"Making API request",
            extra={
                "method": method,
                "endpoint": endpoint,
                "url": url,
            },
        )

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.request(
                        method=method,
                        url=url,
                        json=data,
                        params=params,
                        headers=headers
                    )

                    response.raise_for_status()
                    return response.json()

            except TimeoutException as e:
                logger.warning(
                    f"Request timeout",
                    extra={
                        "endpoint": endpoint,
                        "attempt": attempt + 1,
                        "max_retries": self.max_retries,
                        "timeout_seconds": self.timeout,
                    },
                )
                
                if attempt == self.max_retries - 1:
                    logger.error(
                        f"Request timeout after all retries",
                        extra={
                            "endpoint": endpoint,
                            "attempts": self.max_retries,
                        },
                        exc_info=True,
                    )
                    raise AppTimeoutException(
                        operation=f"{method} {endpoint}",
                        timeout_seconds=self.timeout,
                    )

            except ConnectError as e:
                logger.warning(
                    f"Connection error",
                    extra={
                        "endpoint": endpoint,
                        "attempt": attempt + 1,
                        "max_retries": self.max_retries,
                        "error": str(e),
                    },
                )
                
                if attempt == self.max_retries - 1:
                    logger.error(
                        f"Connection failed after all retries",
                        extra={
                            "endpoint": endpoint,
                            "attempts": self.max_retries,
                        },
                        exc_info=True,
                    )
                    raise ServiceUnavailableException(
                        service_name="Bitnob API",
                        message=f"Failed to connect: {str(e)}",
                    )

            except HTTPError as e:
                if e.response.status_code == 429:
                    logger.warning(
                        f"Rate limit hit",
                        extra={
                            "endpoint": endpoint,
                            "attempt": attempt + 1,
                        },
                    )
                elif e.response.status_code >= 500:
                    logger.warning(
                        f"Server error",
                        extra={
                            "endpoint": endpoint,
                            "status_code": e.response.status_code,
                            "attempt": attempt + 1,
                        },
                    )
                    if attempt == self.max_retries - 1:
                        raise ServiceUnavailableException(
                            service_name="Bitnob API",
                            message=f"Server error: {e.response.status_code}",
                        )
                else:
                    logger.error(
                        f"HTTP error",
                        extra={
                            "endpoint": endpoint,
                            "status_code": e.response.status_code,
                        },
                        exc_info=True,
                    )
                    raise BitnobAPIException(
                        message=f"HTTP error: {e.response.status_code}",
                        status_code=e.response.status_code,
                    )

    async def create_wallet(self, label: Optional[str] = None) -> Dict[str, Any]:
        """Create a new Bitcoin wallet."""
        try:
            request_data = {}
            if label:
                request_data["label"] = label

            response = await self._make_request(
                method="POST",
                endpoint="/api/v1/wallets",
                data=request_data
            )

            wallet_data = {
                "wallet_id": response.get("id") or response.get("wallet_id"),
                "address": response.get("address"),
                "label": response.get("label", label or "Untitled")
            }

            logger.info(f"Wallet created: {wallet_data['wallet_id']}")
            return wallet_data

        except (BitnobAPIException, ServiceUnavailableException):
            raise
        except Exception as e:
            logger.error(f"Failed to create wallet: {str(e)}", exc_info=True)
            raise WalletCreationException(message=f"Wallet creation failed: {str(e)}")

    async def get_wallet_balance(self, wallet_id: str) -> Dict[str, Any]:
        """
        Fetch current wallet balance.
        
        Why this matters for fintech:
        - Real-time balance tracking prevents overdrafts
        - Unconfirmed balance shows pending transactions
        - Required for portfolio valuation and margin calculations
        
        Args:
            wallet_id: The wallet ID to check
            
        Returns:
            Dictionary with balance information
            
        Raises:
            InvalidWalletIdException: If wallet ID format is invalid
            WalletNotFoundException: If wallet not found
            BalanceFetchException: If balance fetch fails
        """
        try:
            # Validate wallet ID format
            if not wallet_id or len(wallet_id) < 3:
                raise InvalidWalletIdException(
                    wallet_id,
                    reason="Wallet ID too short",
                )
            
            response = await self._make_request(
                method="GET",
                endpoint=f"/api/v1/wallets/{wallet_id}/balance"
            )

            balance_data = {
                "wallet_id": wallet_id,
                "balance": float(response.get("balance", 0)),
                "unconfirmed_balance": float(response.get("unconfirmed_balance", 0)),
                "total_balance": float(
                    response.get("total_balance") or 
                    response.get("balance", 0) + response.get("unconfirmed_balance", 0)
                )
            }

            logger.info(f"Balance fetched for {wallet_id}: {balance_data['balance']} BTC")
            return balance_data

        except (InvalidWalletIdException, WalletNotFoundException):
            raise
        except BitnobAPIException as e:
            logger.error(f"API error fetching balance: {e.message}", exc_info=True)
            raise BalanceFetchException(
                wallet_id=wallet_id,
                message=e.message,
                status_code=e.status_code,
            )
        except Exception as e:
            logger.error(
                f"Failed to fetch balance for {wallet_id}: {str(e)}",
                extra={"wallet_id": wallet_id},
                exc_info=True,
            )
            raise BalanceFetchException(
                wallet_id=wallet_id,
                message=f"Balance fetch failed: {str(e)}",
            )

    async def get_wallet_transactions(
        self,
        wallet_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Fetch transaction history for a wallet.
        
        Why this matters for fintech:
        - Complete transaction history is required for AML compliance
        - Transaction analysis detects suspicious patterns
        - Failed transactions indicate potential fraud or disputes
        
        Args:
            wallet_id: The wallet ID to fetch transactions for
            limit: Maximum number of transactions to return
            offset: Pagination offset
            
        Returns:
            Dictionary with transaction list
            
        Raises:
            InvalidWalletIdException: If wallet ID format is invalid
            WalletNotFoundException: If wallet not found
            TransactionFetchException: If transaction fetch fails
        """
        try:
            # Validate inputs
            if not wallet_id or len(wallet_id) < 3:
                raise InvalidWalletIdException(
                    wallet_id,
                    reason="Wallet ID too short",
                )
            
            if limit > 100:
                limit = 100  # Cap limit to prevent abuse
            if limit < 1:
                limit = 1

            logger.debug(
                f"Fetching transactions",
                extra={
                    "wallet_id": wallet_id,
                    "limit": limit,
                    "offset": offset,
                },
            )
            
            response = await self._make_request(
                method="GET",
                endpoint=f"/api/v1/wallets/{wallet_id}/transactions",
                params={
                    "limit": limit,
                    "offset": offset
                }
            )

            # Parse transactions from response
            transactions = []
            tx_list = response.get("transactions", response.get("data", []))

            for tx in tx_list:
                try:
                    # Determine transaction type
                    tx_type = TransactionType.INBOUND
                    if tx.get("type") == "outbound" or tx.get("direction") == "out":
                        tx_type = TransactionType.OUTBOUND

                    # Determine transaction status
                    status = tx.get("status", "pending").lower()
                    if status == "confirmed":
                        tx_status = TransactionStatus.CONFIRMED
                    elif status == "failed":
                        tx_status = TransactionStatus.FAILED
                    else:
                        tx_status = TransactionStatus.PENDING

                    # Parse timestamp
                    timestamp_str = tx.get("timestamp") or tx.get("created_at")
                    try:
                        timestamp = datetime.fromisoformat(
                            timestamp_str.replace('Z', '+00:00')
                        )
                    except (ValueError, AttributeError):
                        timestamp = datetime.utcnow()

                    transaction = TransactionResponse(
                        transaction_id=tx.get("id") or tx.get("txid"),
                        wallet_id=wallet_id,
                        amount=float(tx.get("amount", 0)),
                        transaction_type=tx_type,
                        status=tx_status,
                        timestamp=timestamp,
                        address=tx.get("address") or tx.get("from") or "unknown",
                        confirmations=int(tx.get("confirmations", 0)),
                        fee=float(tx.get("fee")) if tx.get("fee") else None
                    )
                    transactions.append(transaction)

                except Exception as e:
                    logger.warning(
                        f"Failed to parse transaction",
                        extra={
                            "wallet_id": wallet_id,
                            "transaction_id": tx.get("id"),
                            "error": str(e),
                        },
                    )
                    continue

            result = {
                "wallet_id": wallet_id,
                "transactions": transactions,
                "total_count": response.get("total", len(transactions))
            }

            logger.debug(
                f"Transactions fetched",
                extra={
                    "wallet_id": wallet_id,
                    "count": len(transactions),
                    "total": result["total_count"],
                },
            )
            return result

        except (InvalidWalletIdException, WalletNotFoundException):
            raise
        except BitnobAPIException as e:
            logger.error(
                f"API error fetching transactions: {e.message}",
                extra={
                    "wallet_id": wallet_id,
                    "error_code": e.error_code,
                },
                exc_info=True,
            )
            raise TransactionFetchException(
                wallet_id=wallet_id,
                message=e.message,
                status_code=e.status_code,
            )
        except Exception as e:
            logger.error(
                f"Failed to fetch transactions: {str(e)}",
                extra={"wallet_id": wallet_id},
                exc_info=True,
            )
            raise TransactionFetchException(
                wallet_id=wallet_id,
                message=f"Transaction fetch failed: {str(e)}",
            )


# Global client instance
bitnob_client = BitnobClient()
