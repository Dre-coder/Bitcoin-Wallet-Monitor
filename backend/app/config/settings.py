"""
Application configuration.
Loads settings from environment variables with sensible defaults.
"""

import os
from functools import lru_cache
from typing import Optional

# automatically load environment variables from a .env file if present
# (python-dotenv is included in requirements.txt)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv is optional; leaving variables to exist in the shell
    pass


class Settings:
    """Application settings loaded from environment variables."""
    
    # API Keys and External Services
    BITNOB_API_KEY: str = os.getenv("BITNOB_API_KEY", "")
    BITNOB_BASE_URL: str = os.getenv(
        "BITNOB_BASE_URL", "https://api-sandbox.bitnob.co"
    )
    
    # Application Settings
    APP_NAME: str = "Bitcoin Wallet Monitor"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Request Settings
    REQUEST_TIMEOUT: int = 30
    MAX_RETRIES: int = 3
    
    # Fraud Detection Settings
    TRANSACTION_AMOUNT_THRESHOLD: float = float(
        os.getenv("TRANSACTION_AMOUNT_THRESHOLD", "10.0")
    )
    TRANSACTION_RATE_LIMIT: int = 3
    TIME_WINDOW_SECONDS: int = 60
    MAX_FAILED_TRANSACTIONS: int = 5
    
    # Database Settings
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "sqlite:///./bitcoin_wallet.db"
    )
    
    # Security Settings
    REQUIRE_HTTPS: bool = os.getenv("REQUIRE_HTTPS", "False").lower() == "true"
    CORS_ORIGINS: list = os.getenv(
        "CORS_ORIGINS", 
        "http://localhost,http://localhost:3000,http://localhost:5500"
    ).split(",")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    def __init__(self):
        """Validate critical settings on initialization."""
        if not self.BITNOB_API_KEY:
            raise ValueError(
                "BITNOB_API_KEY environment variable must be set. "
                "See .env.example for configuration."
            )

    @staticmethod
    def validate_api_key(api_key: str) -> bool:
        """Validate API key format."""
        return bool(api_key and len(api_key) > 0)


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings instance."""
    return Settings()
