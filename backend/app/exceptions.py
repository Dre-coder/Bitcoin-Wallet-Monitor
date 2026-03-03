"""
Custom exceptions for the application.
Provides structured error handling with error codes and detailed context.
"""


class WalletMonitorException(Exception):
    """Base exception for all application-specific errors."""

    def __init__(
        self,
        message: str,
        error_code: str = "UNKNOWN_ERROR",
        details: dict = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """Convert exception to dictionary representation."""
        return {
            "error": True,
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details,
        }


class BitnobAPIException(WalletMonitorException):
    """Exception raised when Bitnob API returns an error."""

    def __init__(
        self,
        message: str,
        status_code: int = None,
        response_data: dict = None,
        details: dict = None,
    ):
        full_details = details or {}
        if status_code:
            full_details["status_code"] = status_code
        if response_data:
            full_details["response"] = response_data

        super().__init__(
            message=message,
            error_code="BITNOB_API_ERROR",
            details=full_details,
        )
        self.status_code = status_code
        self.response_data = response_data


class WalletNotFoundException(BitnobAPIException):
    """Exception raised when a wallet is not found."""

    def __init__(self, wallet_id: str):
        super().__init__(
            message=f"Wallet '{wallet_id}' not found",
            error_code="WALLET_NOT_FOUND",
            details={"wallet_id": wallet_id},
        )
        self.wallet_id = wallet_id


class InvalidWalletIdException(WalletMonitorException):
    """Exception raised when wallet ID format is invalid."""

    def __init__(self, wallet_id: str, reason: str = None):
        message = f"Invalid wallet ID: '{wallet_id}'"
        if reason:
            message += f" ({reason})"

        super().__init__(
            message=message,
            error_code="INVALID_WALLET_ID",
            details={"wallet_id": wallet_id, "reason": reason},
        )
        self.wallet_id = wallet_id


class TransactionFetchException(BitnobAPIException):
    """Exception raised when transaction fetch fails."""

    def __init__(
        self,
        wallet_id: str,
        message: str = None,
        status_code: int = None,
        response_data: dict = None,
    ):
        msg = message or f"Failed to fetch transactions for wallet '{wallet_id}'"
        super().__init__(
            message=msg,
            error_code="TRANSACTION_FETCH_ERROR",
            status_code=status_code,
            response_data=response_data,
            details={"wallet_id": wallet_id},
        )
        self.wallet_id = wallet_id


class BalanceFetchException(BitnobAPIException):
    """Exception raised when balance fetch fails."""

    def __init__(
        self,
        wallet_id: str,
        message: str = None,
        status_code: int = None,
        response_data: dict = None,
    ):
        msg = message or f"Failed to fetch balance for wallet '{wallet_id}'"
        super().__init__(
            message=msg,
            error_code="BALANCE_FETCH_ERROR",
            status_code=status_code,
            response_data=response_data,
            details={"wallet_id": wallet_id},
        )
        self.wallet_id = wallet_id


class WalletCreationException(BitnobAPIException):
    """Exception raised when wallet creation fails."""

    def __init__(
        self,
        message: str = None,
        label: str = None,
        status_code: int = None,
        response_data: dict = None,
    ):
        msg = message or "Failed to create wallet"
        super().__init__(
            message=msg,
            error_code="WALLET_CREATION_ERROR",
            status_code=status_code,
            response_data=response_data,
            details={"label": label},
        )


class FraudDetectionException(WalletMonitorException):
    """Exception raised during fraud detection analysis."""

    def __init__(
        self,
        message: str,
        wallet_id: str = None,
        transaction_ids: list = None,
    ):
        super().__init__(
            message=message,
            error_code="FRAUD_DETECTION_ERROR",
            details={
                "wallet_id": wallet_id,
                "transaction_ids": transaction_ids or [],
            },
        )
        self.wallet_id = wallet_id


class ValidationException(WalletMonitorException):
    """Exception raised when input validation fails."""

    def __init__(self, field: str, value: str, reason: str):
        super().__init__(
            message=f"Validation failed for field '{field}': {reason}",
            error_code="VALIDATION_ERROR",
            details={
                "field": field,
                "value": value,
                "reason": reason,
            },
        )
        self.field = field
        self.value = value


class ServiceUnavailableException(BitnobAPIException):
    """Exception raised when external service is unavailable."""

    def __init__(self, service_name: str, message: str = None):
        msg = message or f"{service_name} service is currently unavailable"
        super().__init__(
            message=msg,
            error_code="SERVICE_UNAVAILABLE",
            details={"service_name": service_name},
        )
        self.service_name = service_name


class TimeoutException(BitnobAPIException):
    """Exception raised when operation times out."""

    def __init__(self, operation: str, timeout_seconds: int):
        super().__init__(
            message=f"Operation '{operation}' timed out after {timeout_seconds}s",
            error_code="OPERATION_TIMEOUT",
            details={
                "operation": operation,
                "timeout_seconds": timeout_seconds,
            },
        )
        self.operation = operation
        self.timeout_seconds = timeout_seconds
