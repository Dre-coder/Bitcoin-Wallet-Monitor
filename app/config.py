import os
from functools import lru_cache
from typing import Optional


class Settings:
    BITNOB_API_KEY: str = os.getenv("BITNOB_API_KEY", "")
    BITNOB_BASE_URL: str = os.getenv(
        "BITNOB_BASE_URL", "https://api-sandbox.bitnob.co"
    )
    
    APP_NAME: str = "Bitcoin Wallet Monitor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    REQUEST_TIMEOUT: int = 30
    MAX_RETRIES: int = 3
    
    TRANSACTION_AMOUNT_THRESHOLD: float = float(
        os.getenv("TRANSACTION_AMOUNT_THRESHOLD", "10.0")
    )
    TRANSACTION_RATE_LIMIT: int = 3
    TIME_WINDOW_SECONDS: int = 60
    MAX_FAILED_TRANSACTIONS: int = 5
    
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "sqlite:///./bitcoin_wallet.db"
    )
    
    REQUIRE_HTTPS: bool = os.getenv("REQUIRE_HTTPS", "False").lower() == "true"
    CORS_ORIGINS: list = ["http://localhost", "http://localhost:3000"]

    def __init__(self):
        """Validate critical settings on initialization."""
        if not self.BITNOB_API_KEY:
            raise ValueError(
                "BITNOB_API_KEY environment variable must be set. "
                "See .env.example for configuration."
            )

    @staticmethod
    def validate_api_key(api_key: str) -> bool:
        return bool(api_key and len(api_key) > 0)


@lru_cache()
def get_settings() -> Settings:
    return Settings()
