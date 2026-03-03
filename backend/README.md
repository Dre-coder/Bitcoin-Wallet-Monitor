# Bitcoin Wallet Monitor - Backend API

Professional FastAPI backend service for Bitcoin wallet monitoring with real-time fraud detection.

## Architecture Overview

### Folder Structure

```
backend/
├── app/
│   ├── config/              # Configuration management
│   │   ├── settings.py      # Settings from environment variables
│   │   └── __init__.py
│   ├── routes/              # API endpoints (FastAPI routers)
│   │   ├── health.py        # Health check & config endpoints
│   │   ├── wallet.py        # Wallet management endpoints
│   │   └── __init__.py
│   ├── controllers/         # Business logic layer
│   │   ├── wallet_controller.py  # Wallet operations
│   │   └── __init__.py
│   ├── models/              # Pydantic data models
│   │   ├── transaction.py   # Transaction, wallet, and alert models
│   │   └── __init__.py
│   ├── services/            # External service integrations
│   │   ├── bitnob.py        # Bitnob API client
│   │   └── __init__.py
│   ├── middleware/          # HTTP middleware
│   │   ├── logging_middleware.py  # Request logging
│   │   └── __init__.py
│   ├── utils/               # Utility functions
│   │   ├── fraud_detection.py    # Fraud analysis engine
│   │   └── __init__.py
│   ├── exceptions.py        # Custom exceptions
│   ├── logging_config.py    # Structured logging setup
│   ├── main.py              # FastAPI application factory
│   └── __init__.py
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variable template
└── README.md               # This file
```

### Architecture Layers

#### 1. **Routes** (`/routes`)
- **Purpose**: Define API endpoints
- **Responsibility**: HTTP request/response handling
- **Files**: `health.py`, `wallet.py`
- **Pattern**: FastAPI routers with route handlers that delegate to controllers

#### 2. **Controllers** (`/controllers`)
- **Purpose**: Business logic implementation
- **Responsibility**: Orchestrate services, validate inputs, handle errors
- **Files**: `wallet_controller.py`
- **Dependencies**: Services, models, exceptions

#### 3. **Models** (`/models`)
- **Purpose**: Data validation and serialization
- **Responsibility**: Define request/response schemas
- **Framework**: Pydantic
- **Files**: `transaction.py` (all wallet and transaction models)

#### 4. **Services** (`/services`)
- **Purpose**: External integrations
- **Responsibility**: API calls, retries, error handling
- **Files**: `bitnob.py` (Bitnob Bitcoin API client)

#### 5. **Middleware** (`/middleware`)
- **Purpose**: Request/response processing
- **Responsibility**: Logging, authentication, error handling
- **Files**: `logging_middleware.py`

#### 6. **Utils** (`/utils`)
- **Purpose**: Helper functions and business-specific utilities
- **Responsibility**: Fraud detection, calculations
- **Files**: `fraud_detection.py`

#### 7. **Config** (`/config`)
- **Purpose**: Application configuration
- **Responsibility**: Load and validate environment variables
- **Files**: `settings.py`

### Data Flow

```
HTTP Request
    ↓
[Middleware] - Logging, validation
    ↓
[Routes] - Route to handler
    ↓
[Controllers] - Business logic
    ↓
[Services] - External APIs (Bitnob)
    ↓
[Models] - Validate response
    ↓
HTTP Response
```

## Installation & Setup

### 1. Prerequisites

- Python 3.8+
- pip or conda
- Bitnob API key (from https://dashboard-sandbox.bitnob.co)

### 2. Create Virtual Environment

```bash
# Using venv
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your Bitnob API key
# BITNOB_API_KEY=your_actual_api_key_here
```

### 5. Run Development Server

```bash
# From backend directory
python -m uvicorn app.main:app --reload

# Server will start at http://localhost:8000
```

### 6. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Health & Configuration

```
GET  /health    - Health check
GET  /config    - Get application configuration
```

### Wallet Operations

```
POST   /wallet/create                    - Create new wallet
GET    /wallet/{wallet_id}/transactions  - Get transaction history
GET    /wallet/{wallet_id}/alerts        - Get fraud alerts
```

## Environment Variables

### Required

- `BITNOB_API_KEY` - Your Bitnob API key (sandbox)

### Optional

```ini
# Server
DEBUG=False                           # Enable debug mode
LOG_LEVEL=INFO                        # Logging level

# API
BITNOB_BASE_URL=https://api-sandbox.bitnob.co
REQUEST_TIMEOUT=30
MAX_RETRIES=3

# Fraud Detection
TRANSACTION_AMOUNT_THRESHOLD=10.0    # BTC amount for alerts
TRANSACTION_RATE_LIMIT=3              # Max transactions per time window
TIME_WINDOW_SECONDS=60                # Time window for rate limiting
MAX_FAILED_TRANSACTIONS=5             # Alert threshold

# Security
REQUIRE_HTTPS=False
CORS_ORIGINS=http://localhost,http://localhost:3000,http://localhost:5500

# Database
DATABASE_URL=sqlite:///./bitcoin_wallet.db
```

## Error Handling

All errors return consistent JSON format:

```json
{
  "error": true,
  "error_code": "ERROR_CODE",
  "status_code": 400,
  "message": "Human-readable error message",
  "details": {
    "field": "additional_context"
  },
  "path": "/api/path"
}
```

### Exception Hierarchy

```
WalletMonitorException (base)
├── BitnobAPIException
│   ├── WalletNotFoundException
│   ├── TransactionFetchException
│   ├── BalanceFetchException
│   ├── WalletCreationException
│   ├── ServiceUnavailableException
│   └── TimeoutException
├── FraudDetectionException
├── ValidationException
└── InvalidWalletIdException
```

## Fraud Detection

The fraud detector analyzes transactions for suspicious patterns:

### 1. **High-Frequency Transactions**
- Detects rapid-fire transactions
- Alert: > 3 confirmed transactions within 60 seconds
- Severity: HIGH

### 2. **Large Transactions**
- Monitors transaction amounts
- Alert: Transactions > threshold (default 10 BTC)
- Severity: HIGH/MEDIUM/LOW (based on amount)

### 3. **Repeated Failed Transactions**
- Tracks failed transactions
- Alert: ≥ 5 failed transactions
- Severity: MEDIUM

## Logging

Structured logging to:

- **Console**: Human-readable format
- **logs/app.log**: JSON format with context
- **logs/app_errors.log**: Error-specific logs
- **logs/security_audit.log**: Security-related events

Each log includes:
- Timestamp
- Request ID (for tracing)
- Wallet ID (when applicable)
- Duration (for performance monitoring)

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_endpoints.py

# Run specific test
pytest tests/test_endpoints.py::test_health_check
```

## Production Deployment

### Using Uvicorn

```bash
# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

# With SSL
uvicorn app.main:app --host 0.0.0.0 --port 8443 \
  --ssl-keyfile=/path/to/key.pem \
  --ssl-certfile=/path/to/cert.pem
```

### Using Gunicorn + Uvicorn

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Docker

```bash
# Build image
docker build -t bitcoin-wallet-monitor-backend .

# Run container
docker run -e BITNOB_API_KEY=your_key \
  -p 8000:8000 \
  bitcoin-wallet-monitor-backend
```

## Key Design Decisions

### 1. **Modular Architecture**
- Separation of concerns (routes, controllers, services)
- Easy to test and maintain
- Scalable for new features

### 2. **Dependency Injection**
- Controllers receive dependencies (BitnobClient, FraudDetector)
- Testable and flexible
- Clear dependencies

### 3. **Structured Logging**
- JSON format for parsing
- Request tracing with IDs
- Security audit logs

### 4. **Error Handling**
- Custom exception hierarchy
- Consistent error responses
- Detailed context in errors

### 5. **Async/Await**
- Non-blocking I/O for API calls
- Better scalability
- FastAPI native support

## Security Considerations

✓ **API Key Management**
- Never hardcode API keys
- Use environment variables
- Validate on initialization

✓ **Input Validation**
- Pydantic models validate all inputs
- Wallet ID format validation
- Label length limits

✓ **Error Messages**
- Don't expose sensitive details
- Generic messages in production
- Detailed logs for debugging

✓ **Timeouts & Retries**
- API requests timeout after 30s
- Automatic retries (max 3)
- Prevents hanging requests

✓ **CORS Configuration**
- Whitelist frontend origins
- Prevent unauthorized access
- Configurable per environment

## Troubleshooting

### API Key Not Working
```
Error: BITNOB_API_KEY environment variable must be set
```
→ Check `.env` file has `BITNOB_API_KEY=...` set

### Connection Refused
```
Error: Failed to connect to http://localhost:8000
```
→ Ensure backend is running: `python -m uvicorn app.main:app --reload`

### CORS Errors from Frontend
```
Error: Access to XMLHttpRequest has been blocked by CORS policy
```
→ Check `CORS_ORIGINS` in `.env` includes frontend URL

### Rate Limiting
```
Error: 429 Too Many Requests
```
→ Bitnob API limited - wait before retrying

## Support & Resources

- **Bitnob Docs**: https://bitnob.co/api-documentation
- **FastAPI Docs**: https://fastapi.tiangolo.com
- **Pydantic Docs**: https://docs.pydantic.dev
- **Bitcoin Dev Kit**: https://bitcoindevkit.org

## License

Proprietary - Bitcoin Wallet Monitor
