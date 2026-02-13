# Bitcoin Wallet Monitoring Dashboard

A production-style FastAPI application for monitoring Bitcoin wallets with real-time fraud detection. Built with Bitnob APIs (sandbox) and implements fintech security best practices.

## Features

✅ **Wallet Management**
- Create Bitcoin wallets
- Fetch real-time balances (confirmed and unconfirmed)
- Track transaction history

✅ **Fraud Detection**
- High-frequency transaction detection (rapid-fire transactions)
- Large transaction alerts (configurable threshold)
- Repeated failed transaction tracking
- Structured, actionable fraud alerts

✅ **Security & Compliance**
- Environment-based API key management (no hardcoded secrets)
- Input validation on all endpoints
- Comprehensive error handling and logging
- Request timeouts and retry logic
- AML/KYC compliance-friendly architecture

## Project Structure

```
app/
├── main.py                    # FastAPI application and endpoints
├── config.py                  # Configuration from environment variables
├── services/
│   └── bitnob.py             # Bitnob API client with retry logic
├── models/
│   └── transaction.py         # Pydantic models for data validation
└── utils/
    └── fraud_detection.py     # Fraud analysis engine

requirements.txt              # Python dependencies
.env.example                 # Environment variable template
```

## Installation

### 1. Clone and Setup

```bash
cd "Bitcoin Wallet Monitor"
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Bitnob API key
# You need to get this from https://dashboard-sandbox.bitnob.co
```

**Important**: Never commit your `.env` file to version control!

### 4. Run the Application

```bash
# Development mode (with auto-reload)
python -m uvicorn app.main:app --reload

# Production mode
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

### Interactive API Docs

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Endpoints

#### Health Check
```bash
GET /health
```

#### Create Wallet
```bash
POST /wallet/create

Request:
{
    "label": "My Trading Wallet"
}

Response:
{
    "wallet_id": "wallet_123",
    "address": "1A1z7agoat2YLZW51JRLvdcsE2vB9aZg2V",
    "created_at": "2026-01-23T10:30:00Z"
}
```

#### Get Wallet Balance
```bash
GET /wallet/{wallet_id}/balance

Response:
{
    "wallet_id": "wallet_123",
    "balance": 5.25,
    "unconfirmed_balance": 0.05,
    "total_balance": 5.30,
    "last_updated": "2026-01-23T10:30:00Z"
}
```

#### Get Transaction History (with Fraud Analysis)
```bash
GET /wallet/{wallet_id}/transactions?limit=50&offset=0

Response:
{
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
            "confirmations": 6,
            "fee": 0.001
        }
    ],
    "total_count": 50,
    "alerts": [
        {
            "alert_id": "alert_abc123",
            "wallet_id": "wallet_123",
            "alert_type": "LARGE_TRANSACTION",
            "severity": "HIGH",
            "message": "Large outbound transaction of 15 BTC (threshold: 10.0 BTC)",
            "triggered_at": "2026-01-23T10:30:00Z",
            "related_transactions": ["tx_1"],
            "metadata": {
                "amount": 15.0,
                "threshold": 10.0,
                "transaction_type": "outbound"
            }
        }
    ]
}
```

#### Get Fraud Alerts
```bash
GET /wallet/{wallet_id}/alerts

Response:
[
    {
        "alert_id": "alert_abc123",
        "wallet_id": "wallet_123",
        "alert_type": "HIGH_FREQUENCY_TRANSACTIONS",
        "severity": "HIGH",
        "message": "3 transactions detected within 60 seconds (threshold: 3)",
        "triggered_at": "2026-01-23T10:30:00Z",
        "related_transactions": ["tx_1", "tx_2", "tx_3"],
        "metadata": {
            "transaction_count": 3,
            "time_window_seconds": 60,
            "threshold": 3
        }
    }
]
```

## Fraud Detection Rules

The application implements three key fraud detection rules:

### 1. High-Frequency Transactions
**What**: More than 3 confirmed transactions within 60 seconds
**Why**: Indicates bot attack, account compromise, or rapid testing
**Action**: Manual review recommended, possible account suspension

### 2. Large Transactions
**What**: Transaction amount exceeds threshold (default: 10 BTC)
**Why**: Regulatory requirement (AML/KYC), potential money laundering
**Action**: Enhanced due diligence, compliance reporting

### 3. Repeated Failed Transactions
**What**: 5 or more consecutive failed transactions
**Why**: Fraud attempts, disputed charges, sanctions/blacklist
**Action**: Transaction blocking, customer contact

## Configuration

Edit your `.env` file to customize behavior:

```env
# Transaction amount threshold (in BTC)
TRANSACTION_AMOUNT_THRESHOLD=10.0

# Debug mode
DEBUG=False

# API timeout (seconds)
# (Adjusted in config.py if needed)
```

## Security Features

✅ **Secret Management**
- API keys loaded from environment variables only
- Never hardcoded in source code
- `.env` file excluded from version control

✅ **Input Validation**
- All endpoints validate input using Pydantic
- Query parameters bounds-checked
- Wallet IDs and addresses validated

✅ **Error Handling**
- Comprehensive try-catch blocks
- Timeout protection on all API calls
- Automatic retry logic for transient failures
- Consistent error response format

✅ **Logging**
- Structured logging for debugging
- Security events logged (authentication, API calls)
- Error tracking and alerting ready

✅ **Defensive Programming**
- Request timeouts (30 seconds default)
- Max retry attempts (3) for API failures
- Graceful degradation on service failures

## Development

### Running Tests (if tests are added)
```bash
pytest
```

### Code Style
- Following PEP 8 standards
- Type hints on all functions
- Comprehensive docstrings

### Adding New Features

1. **New Fraud Detection Rule**
   - Add method to `FraudDetector` class
   - Follow the naming convention: `_check_*`
   - Include why the rule exists

2. **New API Endpoint**
   - Add to `main.py`
   - Include proper validation
   - Document with docstring and examples

## Example Usage (Python Client)

```python
import httpx
import asyncio

async def example():
    base_url = "http://localhost:8000"
    
    # Create wallet
    async with httpx.AsyncClient() as client:
        # Create wallet
        response = await client.post(
            f"{base_url}/wallet/create",
            json={"label": "Trading Wallet"}
        )
        wallet_data = response.json()
        wallet_id = wallet_data["wallet_id"]
        print(f"Created wallet: {wallet_id}")
        
        # Get balance
        response = await client.get(
            f"{base_url}/wallet/{wallet_id}/balance"
        )
        balance = response.json()
        print(f"Balance: {balance['total_balance']} BTC")
        
        # Get transactions with fraud analysis
        response = await client.get(
            f"{base_url}/wallet/{wallet_id}/transactions"
        )
        data = response.json()
        print(f"Transactions: {len(data['transactions'])}")
        print(f"Fraud alerts: {len(data['alerts'])}")

asyncio.run(example())
```

## Bitnob API Reference

- **Sandbox Dashboard**: https://dashboard-sandbox.bitnob.co
- **API Documentation**: https://docs.bitnob.co
- **API Base URL (Sandbox)**: https://api-sandbox.bitnob.co

## Production Deployment

Before deploying to production:

1. ✅ Switch to production Bitnob API endpoint
2. ✅ Set `REQUIRE_HTTPS=True`
3. ✅ Disable `DEBUG=False`
4. ✅ Set up proper CORS origins
5. ✅ Use a production-grade database (PostgreSQL)
6. ✅ Implement database persistence instead of in-memory storage
7. ✅ Set up monitoring and alerting
8. ✅ Configure logging to centralized service
9. ✅ Add rate limiting
10. ✅ Use environment-specific configuration

## License

Proprietary - Bitcoin Wallet Monitor

## Support

For issues or questions:
1. Check the API documentation at `/docs`
2. Review logs in the console output
3. Verify your Bitnob API key is correct
4. Check network connectivity to Bitnob API

---

**Security Note**: Always keep your `.env` file and API keys secure. Never share credentials or commit them to version control.
