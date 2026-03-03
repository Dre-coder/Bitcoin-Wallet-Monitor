"""Comprehensive unit tests for fraud detection module."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

from app.utils.fraud_detection import FraudDetector
from app.models.transaction import (
    TransactionResponse,
    TransactionStatus,
    TransactionType,
    FraudAlert
)


class TestFraudDetector:
    

    @pytest.fixture
    def detector(self):
        
        return FraudDetector()

    @pytest.fixture
    def sample_transaction(self):
        
        return TransactionResponse(
            transaction_id="tx_001",
            wallet_id="wallet_test",
            amount=1.5,
            transaction_type=TransactionType.INBOUND,
            status=TransactionStatus.CONFIRMED,
            timestamp=datetime.utcnow(),
            address="1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
            confirmations=6,
            fee=0.001
        )

    

    def test_no_alerts_for_normal_transaction_frequency(self, detector, sample_transaction):
        
        now = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=30),
                address="address_1",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_002",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=15),
                address="address_2",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        
        frequency_alerts = [a for a in alerts if a.alert_type == "HIGH_FREQUENCY_TRANSACTIONS"]
        assert len(frequency_alerts) == 0, "Should not alert for normal frequency"

    def test_alert_on_high_frequency_transactions(self, detector):
        
        now = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=50 - i*10),
                address=f"address_{i}",
                confirmations=6
            )
            for i in range(4)  
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        
        frequency_alerts = [a for a in alerts if a.alert_type == "HIGH_FREQUENCY_TRANSACTIONS"]
        assert len(frequency_alerts) == 1, "Should have exactly one frequency alert"
        
        alert = frequency_alerts[0]
        assert alert.severity == "HIGH"
        assert len(alert.related_transactions) == 4
        assert "4 transactions" in alert.message
        assert "60 seconds" in alert.message

    def test_frequency_alert_includes_transaction_ids(self, detector):
        
        now = datetime.utcnow()
        tx_ids = ["tx_001", "tx_002", "tx_003", "tx_004"]
        
        transactions = [
            TransactionResponse(
                transaction_id=tx_id,
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=40 - i*10),
                address=f"address_{i}",
                confirmations=6
            )
            for i, tx_id in enumerate(tx_ids)
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        frequency_alerts = [a for a in alerts if a.alert_type == "HIGH_FREQUENCY_TRANSACTIONS"]
        assert len(frequency_alerts) == 1
        
        alert = frequency_alerts[0]
        assert set(alert.related_transactions) == set(tx_ids)

    def test_pending_transactions_ignored_in_frequency_check(self, detector):
        
        now = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=30),
                address="address_1",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_002",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=20),
                address="address_2",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_003",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=10),
                address="address_3",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_004",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.PENDING,
                timestamp=now - timedelta(seconds=5),
                address="address_4",
                confirmations=0
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        frequency_alerts = [a for a in alerts if a.alert_type == "HIGH_FREQUENCY_TRANSACTIONS"]
        
        # Pending transactions should not trigger frequency alert
        assert len(frequency_alerts) == 0

    def test_transactions_outside_time_window_ignored(self, detector):
        
        now = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=30),
                address="address_1",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_002",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=15),
                address="address_2",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_003",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=90),  # Outside 60-second window
                address="address_3",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_004",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=120),  # Outside window
                address="address_4",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        frequency_alerts = [a for a in alerts if a.alert_type == "HIGH_FREQUENCY_TRANSACTIONS"]
        
        assert len(frequency_alerts) == 0

    

    def test_no_alert_for_normal_transaction_amount(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=5.0,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_1",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        large_tx_alerts = [a for a in alerts if a.alert_type == "LARGE_TRANSACTION"]
        assert len(large_tx_alerts) == 0

    def test_alert_on_large_transaction(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=15.0,  # Above 10 BTC threshold
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_1",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        large_tx_alerts = [a for a in alerts if a.alert_type == "LARGE_TRANSACTION"]
        assert len(large_tx_alerts) == 1
        
        alert = large_tx_alerts[0]
        assert alert.severity == "HIGH"
        assert "15" in alert.message
        assert alert.related_transactions == ["tx_001"]

    def test_severity_calculation_for_large_amounts(self, detector):
        
        # Test MEDIUM severity (between 1.5x and 3x threshold)
        transactions_medium = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=15.0,  # 1.5x of 10
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_1",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions_medium)
        large_tx_alerts = [a for a in alerts if a.alert_type == "LARGE_TRANSACTION"]
        assert large_tx_alerts[0].severity == "MEDIUM"
        
        # Test HIGH severity (above 3x threshold)
        transactions_high = [
            TransactionResponse(
                transaction_id="tx_002",
                wallet_id="wallet_test",
                amount=35.0,  # 3.5x of 10
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_2",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions_high)
        large_tx_alerts = [a for a in alerts if a.alert_type == "LARGE_TRANSACTION"]
        assert large_tx_alerts[0].severity == "HIGH"

    def test_large_transaction_alert_on_inbound_and_outbound(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=12.0,
                transaction_type=TransactionType.INBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_1",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_002",
                wallet_id="wallet_test",
                amount=15.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_2",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        large_tx_alerts = [a for a in alerts if a.alert_type == "LARGE_TRANSACTION"]
        
        assert len(large_tx_alerts) == 2
        assert {a.related_transactions[0] for a in large_tx_alerts} == {"tx_001", "tx_002"}

    
    def test_no_alert_for_few_failed_transactions(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
                wallet_id="wallet_test",
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.FAILED,
                timestamp=datetime.utcnow() - timedelta(seconds=i*10),
                address=f"address_{i}",
                confirmations=0
            )
            for i in range(3)
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        failed_alerts = [a for a in alerts if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        assert len(failed_alerts) == 0

    def test_alert_on_repeated_failed_transactions(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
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
        
        alerts = detector.analyze("wallet_test", transactions)
        
        failed_alerts = [a for a in alerts if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        assert len(failed_alerts) == 1
        
        alert = failed_alerts[0]
        assert alert.severity == "MEDIUM"
        assert "5 consecutive" in alert.message
        assert len(alert.related_transactions) == 5

    def test_failed_transaction_counter_reset_on_success(self, detector):
        
        wallet_id = "wallet_test"
        
        # First batch: 3 failed (below threshold)
        transactions_batch1 = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
                wallet_id=wallet_id,
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.FAILED,
                timestamp=datetime.utcnow() - timedelta(seconds=i*10),
                address=f"address_{i}",
                confirmations=0
            )
            for i in range(3)
        ]
        
        alerts1 = detector.analyze(wallet_id, transactions_batch1)
        failed_alerts1 = [a for a in alerts1 if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        assert len(failed_alerts1) == 0
        
        # Second batch: 1 success (resets counter)
        transactions_batch2 = [
            TransactionResponse(
                transaction_id="tx_success",
                wallet_id=wallet_id,
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_success",
                confirmations=6
            )
        ]
        
        alerts2 = detector.analyze(wallet_id, transactions_batch2)
        
        # Third batch: 4 more failed (counter reset, so below threshold)
        transactions_batch3 = [
            TransactionResponse(
                transaction_id=f"tx_retry_{i:03d}",
                wallet_id=wallet_id,
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.FAILED,
                timestamp=datetime.utcnow() - timedelta(seconds=i*10),
                address=f"address_retry_{i}",
                confirmations=0
            )
            for i in range(4)
        ]
        
        alerts3 = detector.analyze(wallet_id, transactions_batch3)
        failed_alerts3 = [a for a in alerts3 if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        
        # Should still be no alert because counter was reset
        assert len(failed_alerts3) == 0

    
    def test_multiple_alerts_simultaneously(self, detector):
        
        now = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=15.0,  # Large transaction
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=30),
                address="address_1",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_002",
                wallet_id="wallet_test",
                amount=5.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=20),
                address="address_2",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_003",
                wallet_id="wallet_test",
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=10),
                address="address_3",
                confirmations=6
            ),
            TransactionResponse(
                transaction_id="tx_004",
                wallet_id="wallet_test",
                amount=0.5,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=5),
                address="address_4",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        # Should have both frequency alert and large transaction alert
        assert len(alerts) >= 2
        
        alert_types = {a.alert_type for a in alerts}
        assert "HIGH_FREQUENCY_TRANSACTIONS" in alert_types
        assert "LARGE_TRANSACTION" in alert_types

    
    def test_empty_transaction_list(self, detector):
        
        alerts = detector.analyze("wallet_test", [])
        assert len(alerts) == 0

    def test_single_transaction_analysis(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=15.0,  # Large
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_1",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        large_tx_alerts = [a for a in alerts if a.alert_type == "LARGE_TRANSACTION"]
        assert len(large_tx_alerts) == 1

    def test_different_wallets_tracked_independently(self, detector):
        
        # Add failed transactions to wallet_1
        transactions_wallet1 = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
                wallet_id="wallet_1",
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.FAILED,
                timestamp=datetime.utcnow() - timedelta(seconds=i*10),
                address=f"address_{i}",
                confirmations=0
            )
            for i in range(5)
        ]
        
        alerts1 = detector.analyze("wallet_1", transactions_wallet1)
        failed_alerts1 = [a for a in alerts1 if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        assert len(failed_alerts1) == 1  # wallet_1 triggers alert
        
        # Analyze wallet_2 with few failed transactions
        transactions_wallet2 = [
            TransactionResponse(
                transaction_id=f"tx_w2_{i:03d}",
                wallet_id="wallet_2",
                amount=1.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.FAILED,
                timestamp=datetime.utcnow() - timedelta(seconds=i*10),
                address=f"address_w2_{i}",
                confirmations=0
            )
            for i in range(2)
        ]
        
        alerts2 = detector.analyze("wallet_2", transactions_wallet2)
        failed_alerts2 = [a for a in alerts2 if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        
        # wallet_2 should not have alert (independent tracking)
        assert len(failed_alerts2) == 0

    def test_alert_id_generation(self, detector):
        
        now = datetime.utcnow()
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
                wallet_id="wallet_test",
                amount=15.0,  # Large
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=i*10),
                address=f"address_{i}",
                confirmations=6
            )
            for i in range(3)  
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        alert_ids = [a.alert_id for a in alerts]
        
        assert len(alert_ids) == len(set(alert_ids))

    def test_reset_wallet_tracking(self, detector):
        
        # First analysis with failed transactions
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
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
        
        alerts1 = detector.analyze("wallet_test", transactions)
        failed_alerts1 = [a for a in alerts1 if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        assert len(failed_alerts1) == 1  # Alert triggered
        
        # Reset tracking
        detector.reset_wallet_tracking("wallet_test")
        
        # Analyze again - should reset
        alerts2 = detector.analyze("wallet_test", [])
        failed_alerts2 = [a for a in alerts2 if a.alert_type == "REPEATED_FAILED_TRANSACTIONS"]
        assert len(failed_alerts2) == 0

    
    def test_realistic_scenario_normal_trading(self, detector):
        
        base_time = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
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
        
        alerts = detector.analyze("wallet_test", transactions)
        assert len(alerts) == 0

    def test_realistic_scenario_suspicious_activity(self, detector):
        
        now = datetime.utcnow()
        
        transactions = [
            TransactionResponse(
                transaction_id=f"tx_{i:03d}",
                wallet_id="wallet_test",
                amount=20.0,  # Large transactions
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=now - timedelta(seconds=45 - i*15),
                address=f"address_{i}",
                confirmations=6
            )
            for i in range(4)  
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        
        # Should have both types of alerts
        alert_types = {a.alert_type for a in alerts}
        assert "HIGH_FREQUENCY_TRANSACTIONS" in alert_types
        assert "LARGE_TRANSACTION" in alert_types
        assert len(alerts) >= 2

    def test_fraud_alert_structure(self, detector):
        
        transactions = [
            TransactionResponse(
                transaction_id="tx_001",
                wallet_id="wallet_test",
                amount=15.0,
                transaction_type=TransactionType.OUTBOUND,
                status=TransactionStatus.CONFIRMED,
                timestamp=datetime.utcnow(),
                address="address_1",
                confirmations=6
            )
        ]
        
        alerts = detector.analyze("wallet_test", transactions)
        assert len(alerts) > 0
        
        alert = alerts[0]
        
        # Verify all fields are present
        assert hasattr(alert, 'alert_id')
        assert hasattr(alert, 'wallet_id')
        assert hasattr(alert, 'alert_type')
        assert hasattr(alert, 'severity')
        assert hasattr(alert, 'message')
        assert hasattr(alert, 'triggered_at')
        assert hasattr(alert, 'related_transactions')
        assert hasattr(alert, 'metadata')
        
        # Verify values are not empty
        assert alert.alert_id
        assert alert.wallet_id == "wallet_test"
        assert alert.alert_type
        assert alert.severity in ["LOW", "MEDIUM", "HIGH"]
        assert alert.message
        assert alert.triggered_at
        assert isinstance(alert.metadata, dict)
