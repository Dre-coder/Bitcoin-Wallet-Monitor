import pytest
from datetime import datetime, timedelta
from app.models.transaction import (
    TransactionResponse,
    TransactionStatus,
    TransactionType
)
from app.utils.fraud_detection import FraudDetector


@pytest.fixture
def fraud_detector():
    
    return FraudDetector()


@pytest.fixture
def sample_transaction():
    
    return TransactionResponse(
        transaction_id="tx_sample_001",
        wallet_id="wallet_test",
        amount=1.5,
        transaction_type=TransactionType.INBOUND,
        status=TransactionStatus.CONFIRMED,
        timestamp=datetime.utcnow(),
        address="1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
        confirmations=6,
        fee=0.001
    )


@pytest.fixture
def sample_large_transaction():
    
    return TransactionResponse(
        transaction_id="tx_large_001",
        wallet_id="wallet_test",
        amount=15.0,  # Above 10 BTC threshold
        transaction_type=TransactionType.OUTBOUND,
        status=TransactionStatus.CONFIRMED,
        timestamp=datetime.utcnow(),
        address="1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
        confirmations=6,
        fee=0.001
    )


@pytest.fixture
def sample_failed_transaction():
    
    return TransactionResponse(
        transaction_id="tx_failed_001",
        wallet_id="wallet_test",
        amount=1.0,
        transaction_type=TransactionType.OUTBOUND,
        status=TransactionStatus.FAILED,
        timestamp=datetime.utcnow(),
        address="1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
        confirmations=0
    )


@pytest.fixture
def rapid_transactions():
    
    now = datetime.utcnow()
    
    return [
        TransactionResponse(
            transaction_id=f"tx_rapid_{i:03d}",
            wallet_id="wallet_test",
            amount=0.5,
            transaction_type=TransactionType.INBOUND,
            status=TransactionStatus.CONFIRMED,
            timestamp=now - timedelta(seconds=50 - i*15),
            address=f"address_{i}",
            confirmations=6
        )
        for i in range(4)
    ]


@pytest.fixture
def repeated_failed_transactions():
    
    return [
        TransactionResponse(
            transaction_id=f"tx_failed_{i:03d}",
            wallet_id="wallet_test",
            amount=1.0,
            transaction_type=TransactionType.OUTBOUND,
            status=TransactionStatus.FAILED,
            timestamp=datetime.utcnow() - timedelta(seconds=i*10),
            address=f"address_{i}",
            confirmations=0
        )
        for i in range(5)  
    ]


@pytest.fixture
def normal_transactions():
    
    base_time = datetime.utcnow()
    
    return [
        TransactionResponse(
            transaction_id=f"tx_normal_{i:03d}",
            wallet_id="wallet_test",
            amount=0.5 + (i * 0.2),
            transaction_type=TransactionType.INBOUND if i % 2 == 0 else TransactionType.OUTBOUND,
            status=TransactionStatus.CONFIRMED,
            timestamp=base_time - timedelta(hours=i),  # Spread over hours
            address=f"address_{i}",
            confirmations=6
        )
        for i in range(5)
    ]


@pytest.fixture
def suspicious_transactions():
    
    now = datetime.utcnow()
    
    return [
        TransactionResponse(
            transaction_id=f"tx_suspicious_{i:03d}",
            wallet_id="wallet_test",
            amount=20.0,  
            transaction_type=TransactionType.OUTBOUND,
            status=TransactionStatus.CONFIRMED,
            timestamp=now - timedelta(seconds=45 - i*15),
            address=f"address_{i}",
            confirmations=6
        )
        for i in range(4)  
    ]


def pytest_configure(config):
    
    # Register custom markers
    config.addinivalue_line(
        "markers",
        "fraud_detection: Tests for fraud detection module"
    )
    config.addinivalue_line(
        "markers",
        "endpoints: Tests for API endpoints"
    )


def pytest_collection_modifyitems(config, items):
    
    for item in items:
        # Mark fraud detection tests
        if "test_fraud_detection" in item.nodeid:
            item.add_marker(pytest.mark.fraud_detection)
        
        # Mark endpoint tests
        if "test_endpoints" in item.nodeid:
            item.add_marker(pytest.mark.endpoints)
        
        # Mark async tests
        if "asyncio" in item.keywords or item.get_closest_marker("asyncio"):
            item.add_marker(pytest.mark.asyncio)
