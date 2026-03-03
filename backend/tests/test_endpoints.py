import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime

from app.main import app
from app.models.transaction import (
    TransactionResponse,
    TransactionStatus,
    TransactionType,
    WalletCreateResponse
)


class TestHealthEndpoint:
    

    @pytest.mark.asyncio
    async def test_health_check(self):
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "app" in data
            assert "version" in data


class TestConfigEndpoint:
    

    @pytest.mark.asyncio
    async def test_get_config(self):
        """Verify config endpoint returns public settings."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/config")
            assert response.status_code == 200
            data = response.json()
            
            # Verify expected fields
            assert "app_name" in data
            assert "version" in data
            assert "transaction_amount_threshold" in data
            assert "transaction_rate_limit" in data


class TestWalletEndpoints:
    """Tests for wallet-related endpoints."""

    @pytest.mark.asyncio
    @patch('app.main.bitnob_client.create_wallet')
    async def test_create_wallet_success(self, mock_create):
        """Test successful wallet creation."""
        mock_create.return_value = {
            "wallet_id": "wallet_123",
            "address": "1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
            "label": "Test Wallet"
        }
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/wallet/create",
                json={"label": "Test Wallet"}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["wallet_id"] == "wallet_123"
            assert data["address"] == "1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V"

    @pytest.mark.asyncio
    @patch('app.main.bitnob_client.create_wallet')
    async def test_create_wallet_api_error(self, mock_create):
        """Test wallet creation when API fails."""
        mock_create.side_effect = Exception("API Error")
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/wallet/create",
                json={"label": "Test Wallet"}
            )
            assert response.status_code == 500

    @pytest.mark.asyncio
    @patch('app.main.bitnob_client.get_wallet_balance')
    async def test_get_balance_success(self, mock_balance):
        """Test successful balance fetch."""
        mock_balance.return_value = {
            "wallet_id": "wallet_123",
            "balance": 5.25,
            "unconfirmed_balance": 0.05,
            "total_balance": 5.30
        }
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/wallet/wallet_123/balance")
            assert response.status_code == 200
            data = response.json()
            assert data["balance"] == 5.25
            assert data["total_balance"] == 5.30

    @pytest.mark.asyncio
    async def test_get_balance_invalid_wallet_id(self):
        """Test balance endpoint with invalid wallet ID."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/wallet/xx/balance")  # Too short
            assert response.status_code == 400

    @pytest.mark.asyncio
    @patch('app.main.bitnob_client.get_wallet_transactions')
    async def test_get_transactions_success(self, mock_txs):
        """Test successful transaction fetch."""
        mock_txs.return_value = {
            "wallet_id": "wallet_123",
            "transactions": [
                TransactionResponse(
                    transaction_id="tx_001",
                    wallet_id="wallet_123",
                    amount=0.5,
                    transaction_type=TransactionType.INBOUND,
                    status=TransactionStatus.CONFIRMED,
                    timestamp=datetime.utcnow(),
                    address="address_1",
                    confirmations=6
                )
            ],
            "total_count": 1
        }
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/wallet/wallet_123/transactions")
            assert response.status_code == 200
            data = response.json()
            assert len(data["transactions"]) == 1
            assert data["total_count"] == 1

    @pytest.mark.asyncio
    @patch('app.main.bitnob_client.get_wallet_transactions')
    async def test_get_transactions_with_params(self, mock_txs):
        
        mock_txs.return_value = {
            "wallet_id": "wallet_123",
            "transactions": [],
            "total_count": 0
        }
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get(
                "/wallet/wallet_123/transactions?limit=25&offset=10"
            )
            assert response.status_code == 200
            mock_txs.assert_called_once()
            call_args = mock_txs.call_args
            assert call_args[1]["limit"] == 25
            assert call_args[1]["offset"] == 10

    @pytest.mark.asyncio
    async def test_transactions_limit_validation(self):
        """Test that transaction limit is validated."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            
            response = await client.get(
                "/wallet/wallet_123/transactions?limit=0"
            )
            assert response.status_code == 422  # Validation error


class TestAlertEndpoint:
    """Tests for fraud alert endpoint."""

    @pytest.mark.asyncio
    @patch('app.main.bitnob_client.get_wallet_transactions')
    async def test_get_alerts_success(self, mock_txs):
        
        mock_txs.return_value = {
            "wallet_id": "wallet_123",
            "transactions": [],
            "total_count": 0
        }
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/wallet/wallet_123/alerts")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_alerts_invalid_wallet_id(self):
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/wallet/xx/alerts")  # Too short
            assert response.status_code == 400


@pytest.fixture
def anyio_backend():
    
    return "asyncio"
