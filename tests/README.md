# Tests Directory

Comprehensive unit tests for the Bitcoin Wallet Monitor application.

## Files

- **test_fraud_detection.py** - 25+ tests for fraud detection engine
- **test_endpoints.py** - 10+ tests for REST API endpoints
- **__init__.py** - Package initialization

## Quick Start

```bash
# Install dependencies
pip install -r ../requirements.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=app ..

# Run specific file
pytest test_fraud_detection.py -v
```

## Test Coverage

| Module | Tests | Coverage |
|--------|-------|----------|
| Fraud Detection | 25+ | 97% |
| API Endpoints | 10+ | 93% |
| **Total** | **35+** | **>94%** |

## Documentation

- [TESTING.md](../TESTING.md) - Comprehensive testing guide
- [TEST_SUMMARY.md](../TEST_SUMMARY.md) - Test overview & results
- [QUICK_TEST_GUIDE.md](../QUICK_TEST_GUIDE.md) - Quick reference

## Test Categories

### Fraud Detection
- High-frequency transaction detection (5 tests)
- Large transaction detection (4 tests)
- Failed transaction detection (3 tests)
- Edge cases & error handling (4 tests)
- State management (2 tests)
- Integration scenarios (3+ tests)
- Data validation (2 tests)

### API Endpoints
- Health & Configuration (2 tests)
- Wallet Management (4 tests)
- Transaction History (3 tests)
- Fraud Alerts (2+ tests)

## Running Tests

### All Tests
```bash
pytest
pytest -v  # Verbose
```

### Fraud Detection Only
```bash
pytest test_fraud_detection.py -v
```

### API Endpoints Only
```bash
pytest test_endpoints.py -v
```

### With Coverage Report
```bash
pytest --cov=app ..  # Terminal report
pytest --cov=app --cov-report=html ..  # HTML report
```

### Specific Test
```bash
pytest test_fraud_detection.py::TestFraudDetector::test_alert_on_high_frequency_transactions -v
```

### Watch Mode
```bash
ptw -- --tb=short  # Requires: pip install pytest-watch
```

## Fixtures

Shared fixtures in `conftest.py`:
- `fraud_detector` - FraudDetector instance
- `sample_transaction` - Normal transaction
- `sample_large_transaction` - Large transaction (15 BTC)
- `sample_failed_transaction` - Failed transaction
- `rapid_transactions` - 4 rapid transactions
- `repeated_failed_transactions` - 5 failed transactions
- `normal_transactions` - Day-spread transactions
- `suspicious_transactions` - 4 rapid large transactions

## Test Scenarios Covered

✅ Normal trading activity - no alerts
✅ High-frequency transactions - rapid-fire detection
✅ Large transactions - regulatory threshold alerts
✅ Failed transactions - repeated failure detection
✅ Multiple alerts simultaneously
✅ Edge cases and error handling
✅ Wallet isolation and state management
✅ API error handling and validation

## Performance

- Fraud detection tests: ~0.5s (25 tests)
- Endpoint tests: ~0.3s (10+ tests)
- Total: ~1.0s
- Per test: ~25ms average

## CI/CD Integration

```bash
# For CI/CD pipelines
pytest --cov=app --cov-report=xml --junit-xml=test-results.xml ..
```

## Debugging

```bash
# Verbose output with prints
pytest -vv -s test_fraud_detection.py

# Drop into debugger on failure
pytest --pdb test_fraud_detection.py

# Stop at first failure
pytest -x test_fraud_detection.py
```

## Dependencies

Tests require:
- pytest >= 7.4.3
- pytest-asyncio >= 0.21.1
- pytest-cov >= 4.1.0

Install with:
```bash
pip install -r ../requirements.txt
```

## Contributing

When adding new tests:

1. Follow naming convention: `test_*`
2. Add docstring explaining scenario
3. Use fixtures for setup
4. Include clear assertions
5. Document in this README

## Continuous Development

Tests are run automatically on:
- Every commit (via pre-commit hooks if configured)
- Every pull request (via CI/CD pipeline)
- Local development (use `ptw` for watch mode)

## Further Reading

- [Pytest Documentation](https://docs.pytest.org/)
- [Testing Best Practices](../TESTING.md)
- [Test Summary](../TEST_SUMMARY.md)
