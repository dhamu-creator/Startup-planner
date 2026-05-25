# Startup Planner AI – Enterprise Edition

An advanced, production-ready AI startupanalysis platform built with **FastAPI**, **Groq**, **PostgreSQL**, and **Redis**. Analyze any startup idea in any language with comprehensive market insights, risks, competitors, financial projections, and more.

## ✨ Key Features

### Core Capabilities
- **🤖 AI-Powered Analysis** – Uses Groq (Llama-3.1) for intelligent startup evaluation
- **🌍 Multi-Language Support** – Responds in any language the user inputs
- **💾 History & Caching** – Fast response times with Redis caching
- **📊 Structured Reports** – Consistent, well-formatted analysis output

### Enterprise Features
- **👤 User Authentication** – JWT-based auth with user accounts
- **🔐 Secure API** – Rate limiting & API key management
- **📁 Database Persistence** – PostgreSQL with SQLAlchemy ORM
- **📄 PDF Export** – Generate downloadable reports
- **📧 Email Delivery** – Send analysis via email
- **💳 Payment Integration** – Stripe for monetization
- **📈 Analytics Dashboard** – Track user behavior & usage
- **🔌 Admin Panel** – User management & system stats
- **📝 Logging** – Structured logging with Structlog
- **🐳 Docker Ready** – Full containerization with docker-compose

### Developer Experience
- **✅ Test Suite** – Comprehensive pytest tests
- **📚 Auto-Docs** – Swagger UI & OpenAPI specs
- **⚡ Rate Limiting** – Prevent abuse with SlowAPI
- **🔄 WebSocket Ready** – Framework for real-time updates

---

## 🚀 Quick Start

### 1. Clone & Setup Environment

```bash
git clone <repo-url>
cd startup-planner
cp .env.example .env
```

Edit `.env` with your credentials:

```env
GROQ_API_KEY=your_api_key_here
DATABASE_URL=postgresql://startup_user:startup_pass@localhost:5432/startup_planner
STRIPE_API_KEY=sk_test_your_key
SECRET_KEY=your-secret-key
ENVIRONMENT=development
```

### 2. Install Dependencies

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### 3. Setup Database

```bash
# With Docker
docker-compose up -d

# Or manually with PostgreSQL installed
alembic upgrade head
```

### 4. Run the Server

```bash
uvicorn app.main:app --reload
```

Open: **http://127.0.0.1:8000**

---

## 📘 API Documentation

### Auto-Generated Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Core Endpoints

#### Public Analysis
```http
POST /api/analyze
Content-Type: application/json

{
  "idea": "AI-powered pet care automation startup",
  "language": "English"
}
```

**Response:**
```json
{
  "result": "Detailed startup analysis...",
  "id": 1,
  "created_at": "2026-02-12T10:30:00Z"
}
```

#### Export as PDF
```http
POST /api/analyze/pdf
```

#### Send via Email
```http
POST /api/analyze/email
?email=user@example.com
```

#### Authentication
```http
POST /api/auth/register
{
  "email": "user@example.com",
  "password": "secure_password",
  "full_name": "John Doe"
}

POST /api/auth/login
{
  "email": "user@example.com",
  "password": "secure_password"
}
```

#### Admin Dashboard
```http
GET /api/admin/users
GET /api/admin/analytics/stats
```

#### Payment
```http
POST /api/payment/create-checkout-session
{
  "price_id": "price_xxxxx"
}
```

---

## 🏗️ Project Structure

```
startup-planner/
├── app/
│   ├── api/
│   │   ├── routes.py       # Main analysis endpoints
│   │   ├── auth.py         # Authentication endpoints
│   │   ├── admin.py        # Admin dashboard endpoints
│   │   ├── payment.py      # Payment integration
│   │   └── __init__.py
│   ├── core/
│   │   ├── config.py       # Environment & settings
│   │   ├── database.py     # SQLAlchemy setup
│   │   ├── security.py     # JWT & password hashing
│   │   └── prompt.py       # AI prompt templates
│   ├── utils/
│   │   ├── logger.py       # Structured logging
│   │   ├── cache.py        # Redis caching
│   │   ├── pdf_export.py   # PDF generation
│   │   ├── email_service.py # Email delivery
│   │   └── __init__.py
│   ├── services/
│   │   ├── groq.py         # Groq API integration
│   │   └── __init__.py
│   ├── models.py           # SQLAlchemy ORM models
│   ├── schemas.py          # Pydantic request/response models
│   └── main.py             # FastAPI application entry
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── tests/
│   ├── test_auth.py
│   ├── test_analyze.py
│   └── __init__.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🧪 Testing

Run the test suite:

```bash
pytest tests/ -v

# With coverage
pytest tests/ --cov=app
```

---

## 🐳 Docker Deployment

```bash
# Build and start all services
docker-compose up --build

# Services will be available at:
# - API: http://localhost:8000
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379
```

---

## 🔒 Security Best Practices

1. **Environment Variables**: Never commit `.env` file; use `.env.example` as template
2. **API Keys**: Rotate Groq, Stripe, and JWT secrets regularly
3. **Database**: Use strong PostgreSQL passwords; enable SSL in production
4. **CORS**: Restrict origins to trusted domains in production
5. **Rate Limiting**: Adjust limits based on expected traffic
6. **Logging**: Monitor logs for suspicious activities

---

## 📈 Performance Optimization

- **Caching**: Analysis results cached for 24 hours in Redis
- **Database Indexing**: Indexes on `email`, `analysis.id`, `created_at`
- **Async Support**: Ready for async/await patterns
- **Connection Pooling**: SQLAlchemy manages connection pools

---

## 💰 Monetization

The platform includes Stripe integration for:
- One-time payments for premium analysis
- Subscription-based access
- Pay-per-analysis pricing

Configure your Stripe dashboard and update `STRIPE_API_KEY` in `.env`.

---

## 📞 Support & Contributing

For issues, feature requests, or contributions, please open an issue or submit a PR.

---

## 📄 License

MIT License. See LICENSE file for details.

---

## 🎯 Roadmap

- [ ] Real-time WebSocket streaming for analysis
- [ ] Advanced analytics dashboard (Charts & insights)
- [ ] Team collaboration features
- [ ] API key management for third-party integrations
- [ ] Custom analysis templates
- [ ] Integration with CRM systems (Salesforce, HubSpot)
- [ ] Multi-LLM support (OpenAI, Anthropic, etc.)

---

**Built with ❤️ for entrepreneurs & investors**
