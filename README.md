# 🚀 Bitcoin Wallet Monitor - Frontend/Backend Architecture

> **Professional cryptocurrency wallet monitoring platform with real-time fraud detection**

## ⚡ Quick Start (5 minutes)

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add BITNOB_API_KEY=...
python -m uvicorn app.main:app --reload
```

**Backend runs at:** http://localhost:8000  
**API Docs:** http://localhost:8000/docs

### Frontend
```bash
cd frontend
python -m http.server 5500
```

**Frontend runs at:** http://localhost:5500

---

## 📚 Documentation

Choose the guide that matches your need:

| Document | Purpose | Audience |
|----------|---------|----------|
| **[README_NEW.md](README_NEW.md)** | 📖 Project overview & architecture | Everyone |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | 🏗️ Complete architecture guide | Developers |
| **[REFACTORING_SUMMARY.md](REFACTORING_SUMMARY.md)** | 🔄 Migration & changes overview | Team leads |
| **[FILE_LISTING.md](FILE_LISTING.md)** | 📋 File inventory & relationships | Code reviewers |
| **[backend/README.md](backend/README.md)** | ⚙️ Backend setup & API reference | Backend devs |
| **[frontend/README.md](frontend/README.md)** | 🎨 Frontend setup & deployment | Frontend devs |

---

## 📁 Project Structure

```
bitcoin-wallet-monitor/
├── backend/              ← FastAPI Python backend
│   ├── app/
│   │   ├── config/       ← Configuration
│   │   ├── routes/       ← API endpoints
│   │   ├── controllers/  ← Business logic
│   │   ├── models/       ← Data models
│   │   ├── services/     ← External APIs
│   │   ├── middleware/   ← HTTP middleware
│   │   ├── utils/        ← Utilities
│   │   └── main.py       ← FastAPI app
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/             ← Web UI (HTML/CSS/JS)
│   ├── index.html
│   ├── css/style.css
│   ├── js/
│   │   ├── config.js
│   │   ├── api-client.js
│   │   └── app.js
│   ├── .env.example
│   └── README.md
│
├── tests/                ← Test suite
├── ARCHITECTURE.md       ← Complete architecture guide
└── [documentation files]
```

---

## ✨ Features

✅ **Wallet Management**
- Create Bitcoin wallets
- Track transaction history
- Monitor balance in real-time

✅ **Fraud Detection**
- High-frequency transactions
- Large transaction alerts
- Repeated failed transactions

✅ **Professional Architecture**
- Clean separation (Frontend/Backend)
- Modular design (Routes → Controllers → Services)
- Production-ready (logging, error handling, security)

✅ **Complete Documentation**
- 6 comprehensive guides
- API documentation (OpenAPI/Swagger)
- Deployment instructions

---

## 🔐 Security Features

✅ API key validation  
✅ Input validation (Pydantic)  
✅ CORS configured  
✅ Request timeouts & retries  
✅ Structured logging  
✅ Error messages don't leak internals  
✅ Environment-based configuration  

---

## 🎯 Architecture Highlights

### Backend
- **Routes** - HTTP endpoints
- **Controllers** - Business logic
- **Services** - External API integration
- **Models** - Data validation

### Frontend
- **No frameworks** - Vanilla JavaScript
- **Responsive** - Mobile-first design
- **Lightweight** - Single HTML file
- **Easy deployment** - Works on any static host

---

## 🚀 Deployment

| Component | Options |
|-----------|---------|
| **Backend** | Docker, AWS, Google Cloud, Azure, self-hosted |
| **Frontend** | Netlify, Vercel, AWS S3, GitHub Pages, any static host |

See [backend/README.md](backend/README.md) and [frontend/README.md](frontend/README.md) for detailed instructions.

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend/app

# Run specific test
pytest tests/test_endpoints.py::test_create_wallet
```

---

## 📝 Configuration

### Backend
Edit `backend/.env`:
```bash
BITNOB_API_KEY=your_api_key
DEBUG=False
CORS_ORIGINS=http://localhost,http://localhost:5500
```

### Frontend
Edit `frontend/js/config.js`:
```javascript
window.API_BASE_URL = 'http://localhost:8000';
```

---

## 🐛 Troubleshooting

**Backend won't start**
```
→ Check BITNOB_API_KEY is set in backend/.env
```

**Frontend can't reach backend**
```
→ Verify backend is running at http://localhost:8000
→ Check API_BASE_URL in frontend/js/config.js
→ Check CORS_ORIGINS in backend/.env includes frontend URL
```

**CORS error**
```
→ Update CORS_ORIGINS in backend/.env
```

---

## 🎓 Learning Resources

- **FastAPI**: https://fastapi.tiangolo.com
- **Pydantic**: https://docs.pydantic.dev
- **Bitcoin**: https://bitcoin.org
- **Bitnob**: https://bitnob.co

---

## 📄 License

Proprietary - Bitcoin Wallet Monitor

---

**Start with:** [README_NEW.md](README_NEW.md) for complete overview  
**Deep dive:** [ARCHITECTURE.md](ARCHITECTURE.md) for detailed guide
