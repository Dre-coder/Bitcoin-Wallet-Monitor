"""
Fraud detection utility.
Analyzes transactions for suspicious patterns using configurable rules.
"""

import logging
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict

from app.models.transaction import (
    TransactionResponse,
    FraudAlert,
    TransactionStatus,
)
from app.config import get_settings
from app.exceptions import FraudDetectionException

logger = logging.getLogger(__name__)
settings = get_settings()


class FraudDetector:
    """Detects suspicious transaction patterns."""

    def __init__(self):
        """Initialize fraud detector."""
        self._failed_transaction_count: Dict[str, int] = defaultdict(int)

    def analyze(self, wallet_id: str, transactions: List[TransactionResponse]) -> List[FraudAlert]:
        """Analyze transactions for fraud patterns."""
        alerts: List[FraudAlert] = []

        try:
            # Check for high-frequency transactions
            freq = self._check_transaction_frequency(wallet_id, transactions)
            if freq:
                alerts.append(freq)

            # Check for large transactions
            for tx in transactions:
                if tx.amount > settings.TRANSACTION_AMOUNT_THRESHOLD:
                    severity = self._calculate_severity(tx.amount)
                    alert = FraudAlert(
                        alert_id=self._generate_alert_id(),
                        wallet_id=wallet_id,
                        alert_type="LARGE_TRANSACTION",
                        severity=severity,
                        message=(
                            f"Large {tx.transaction_type} transaction of {tx.amount} BTC"
                        ),
                        related_transactions=[tx.transaction_id],
                        metadata={
                            "amount": tx.amount,
                            "threshold": settings.TRANSACTION_AMOUNT_THRESHOLD,
                        },
                    )
                    alerts.append(alert)

            # Check for repeated failed transactions
            failed_count = sum(1 for tx in transactions if tx.status == TransactionStatus.FAILED)
            if failed_count > 0:
                self._failed_transaction_count[wallet_id] = failed_count
            else:
                self._failed_transaction_count[wallet_id] = 0

            if self._failed_transaction_count[wallet_id] >= settings.MAX_FAILED_TRANSACTIONS:
                failed_txs = [tx.transaction_id for tx in transactions if tx.status == TransactionStatus.FAILED]
                alert = FraudAlert(
                    alert_id=self._generate_alert_id(),
                    wallet_id=wallet_id,
                    alert_type="REPEATED_FAILED_TRANSACTIONS",
                    severity="MEDIUM",
                    message=(
                        f"{self._failed_transaction_count[wallet_id]} consecutive failed transactions detected"
                    ),
                    related_transactions=failed_txs,
                    metadata={"failed_count": self._failed_transaction_count[wallet_id]},
                )
                alerts.append(alert)

            logger.info(f"Fraud analysis complete: {len(alerts)} alerts for {wallet_id}")
            return alerts

        except FraudDetectionException:
            raise
        except Exception as e:
            logger.error(f"Unexpected error in fraud analysis: {e}", exc_info=True)
            raise FraudDetectionException(wallet_id=wallet_id, message=str(e))

    def _check_transaction_frequency(self, wallet_id: str, transactions: List[TransactionResponse]) -> Optional[FraudAlert]:
        """Check for high-frequency transactions within time window."""
        if not transactions:
            return None

        now = datetime.utcnow()
        window_start = now - timedelta(seconds=settings.TIME_WINDOW_SECONDS)
        recent_transactions = [tx for tx in transactions if tx.timestamp >= window_start and tx.status == TransactionStatus.CONFIRMED]

        if len(recent_transactions) > settings.TRANSACTION_RATE_LIMIT:
            transaction_ids = [tx.transaction_id for tx in recent_transactions]
            alert = FraudAlert(
                alert_id=self._generate_alert_id(),
                wallet_id=wallet_id,
                alert_type="HIGH_FREQUENCY_TRANSACTIONS",
                severity="HIGH",
                message=(f"{len(recent_transactions)} transactions detected within {settings.TIME_WINDOW_SECONDS} seconds"),
                related_transactions=transaction_ids,
                metadata={"transaction_count": len(recent_transactions), "time_window_seconds": settings.TIME_WINDOW_SECONDS},
            )
            return alert

        return None

    @staticmethod
    def _generate_alert_id() -> str:
        """Generate unique alert ID."""
        return f"alert_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def _calculate_severity(amount: float) -> str:
        """Calculate alert severity based on transaction amount."""
        thresh = settings.TRANSACTION_AMOUNT_THRESHOLD
        if amount >= 3 * thresh:
            return "HIGH"
        if amount >= 1.5 * thresh:
            return "MEDIUM"
        return "LOW"
