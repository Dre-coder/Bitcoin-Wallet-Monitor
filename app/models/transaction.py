"""
Transaction data models.
Defines Pydantic models for request/response validation and data serialization.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, validator


class TransactionStatus(str, Enum):
    """Transaction status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"


class TransactionType(str, Enum):
    """Transaction type enumeration."""
    INBOUND = "inbound"
    OUTBOUND = "outbound"


class TransactionResponse(BaseModel):
    """
    Transaction response model from Bitnob API.
    Represents a single Bitcoin transaction.
    """
    transaction_id: str = Field(..., description="Unique transaction ID")
    wallet_id: str = Field(..., description="Associated wallet ID")
    amount: float = Field(..., description="Transaction amount in BTC")
    transaction_type: TransactionType = Field(..., description="Inbound or outbound")
    status: TransactionStatus = Field(..., description="Current transaction status")
    timestamp: datetime = Field(..., description="Transaction timestamp")
    address: str = Field(..., description="Counterparty address")
    confirmations: int = Field(default=0, description="Number of confirmations")
    fee: Optional[float] = Field(None, description="Transaction fee in BTC")

    class Config:
        """Pydantic model configuration."""
        use_enum_values = False


class FraudAlert(BaseModel):
    """
    Fraud detection alert model.
    Raised when suspicious patterns are detected.
    """
    alert_id: str = Field(..., description="Unique alert identifier")
    wallet_id: str = Field(..., description="Wallet where alert occurred")
    alert_type: str = Field(..., description="Type of fraud detected")
    severity: str = Field(
        ..., 
        description="Alert severity: LOW, MEDIUM, or HIGH"
    )
    message: str = Field(..., description="Human-readable alert message")
    triggered_at: datetime = Field(default_factory=datetime.utcnow)
    related_transactions: List[str] = Field(
        default_factory=list,
        description="Transaction IDs that triggered the alert"
    )
    metadata: dict = Field(
        default_factory=dict,
        description="Additional context about the alert"
    )

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "alert_id": "alert_123",
                "wallet_id": "wallet_456",
                "alert_type": "HIGH_FREQUENCY_TRANSACTIONS",
                "severity": "HIGH",
                "message": "3 transactions detected within 60 seconds",
                "triggered_at": "2026-01-23T10:30:00Z",
                "related_transactions": ["tx_1", "tx_2", "tx_3"],
                "metadata": {
                    "transaction_count": 3,
                    "time_window_seconds": 60
                }
            }
        }


class WalletBalance(BaseModel):
    """Bitcoin wallet balance information."""
    wallet_id: str = Field(..., description="Wallet ID")
    balance: float = Field(..., description="Current balance in BTC")
    unconfirmed_balance: float = Field(
        default=0.0, 
        description="Unconfirmed balance in BTC"
    )
    total_balance: float = Field(..., description="Total balance in BTC")
    last_updated: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "wallet_id": "wallet_123",
                "balance": 5.25,
                "unconfirmed_balance": 0.05,
                "total_balance": 5.30,
                "last_updated": "2026-01-23T10:30:00Z"
            }
        }


class WalletCreate(BaseModel):
    """Request model for wallet creation."""
    label: Optional[str] = Field(
        None, 
        description="Optional label for the wallet"
    )

    @validator('label')
    def label_length(cls, v: Optional[str]) -> Optional[str]:
        """Validate label length for security."""
        if v and len(v) > 100:
            raise ValueError("Label must not exceed 100 characters")
        return v


class WalletCreateResponse(BaseModel):
    """Response model for wallet creation."""
    wallet_id: str = Field(..., description="Newly created wallet ID")
    address: str = Field(..., description="Bitcoin address for the wallet")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "wallet_id": "wallet_123",
                "address": "1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
                "created_at": "2026-01-23T10:30:00Z"
            }
        }


class TransactionList(BaseModel):
    """Paginated list of transactions."""
    wallet_id: str = Field(..., description="Wallet ID")
    transactions: List[TransactionResponse] = Field(
        ..., 
        description="List of transactions"
    )
    total_count: int = Field(..., description="Total number of transactions")
    alerts: List[FraudAlert] = Field(
        default_factory=list,
        description="Any fraud alerts detected"
    )

    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "wallet_id": "wallet_123",
                "transactions": [
                    {
                        "transaction_id": "tx_1",
                        "wallet_id": "wallet_123",
                        "amount": 0.5,
                        "transaction_type": "inbound",
                        "status": "confirmed",
                        "timestamp": "2026-01-23T10:30:00Z",
                        "address": "1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
                        "confirmations": 6
                    }
                ],
                "total_count": 1,
                "alerts": []
            }
        }
