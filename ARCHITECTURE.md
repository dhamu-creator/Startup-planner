# Architecture & Design Decisions

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                            │
│                  (Web UI, Mobile Apps, API)                    │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS
┌────────────────────────────▼────────────────────────────────────┐
│                    API Gateway / Load Balancer                  │
│                   (Nginx, AWS ALB, etc.)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                   FastAPI Application                           │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐   │
│  │ Auth Module │  │ Analysis API │  │ Admin Dashboard    │   │
│  │ (JWT)       │  │ (Groq)       │  │ (Stats)             │   │
│  └─────────────┘  └──────────────┘  └─────────────────────┘   │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐   │
│  │ Payment API │  │ Email Service│  │ PDF Export         │   │
│  │ (Stripe)    │  │ (SMTP)       │  │ (ReportLab)        │   │
│  └─────────────┘  └──────────────┘  └─────────────────────┘   │
└─────┬──────────────────┬──────────────────┬────────────────────┘
      │                  │                  │
      ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────────┐
│ PostgreSQL   │  │ Redis Cache  │  │ Groq LLM API    │
│ (Data)       │  │ (Performance)│  │ (Intelligence)  │
└──────────────┘  └──────────────┘  └──────────────────┘
```

---

## Technology Stack

### Backend
- **Framework**: FastAPI 0.111.0 – Modern, fast, async-ready Python web framework
- **Server**: Uvicorn – ASGI server with auto-reload & multi-worker support
- **ORM**: SQLAlchemy 2.0 – Database abstraction with async support
- **Database**: PostgreSQL 15 – Reliable, ACID-compliant relational DB
- **Cache**: Redis 7 – In-memory data store for caching & sessions

### AI/ML
- **LLM Provider**: Groq API – Fast inference with Llama-3.1 models
- **Language Model**: Llama-3.1-8B-Instant – 70B+ tokens/sec throughput

### Authentication & Security
- **JWT**: PyJWT – Token-based authentication
- **Password Hashing**: Passlib + Bcrypt – Secure password storage
- **CORS**: Built-in fastapi middleware – Cross-origin safety

### API Features
- **Rate Limiting**: SlowAPI – Token bucket algorithm (default: 100 req/min)
- **Validation**: Pydantic v2 – Runtime type checking & automatic documentation
- **Documentation**: Swagger UI + ReDoc – Auto-generated from code

### Export & Delivery
- **PDF Generation**: ReportLab 4.0 – Server-side PDF creation
- **Email Service**: smtplib – SMTP for email notifications
- **attachments**: Python-Multipart – Large file upload support

### Payments
- **Stripe Integration**: stripe 7.8.0 – Payment processing & webhooks
- **Checkout**: Server-side sessions secure handling

### Logging & Monitoring
- **Structured Logging**: Structlog 23.2 – JSON-formatted logs
- **Log Aggregation**: Ready for ELK/Splunk integration

### Testing
- **Framework**: Pytest 7.4 – Parallel test execution
- **Async Testing**: Pytest-asyncio – Async test support
- **HTTP Client**: httpx – Testing HTTP endpoints

### Deployment
- **Containerization**: Docker – Consistent environments
- **Orchestration**: Docker Compose – Multi-service local/staging
- **Cloud Ready**: AWS ECS, Heroku, DigitalOcean App Platform supported

---

## Database Design

### Schema

```sql
-- Users table
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password VARCHAR(255) NOT NULL,
  full_name VARCHAR(255),
  is_active BOOLEAN DEFAULT true,
  is_admin BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analysis results
CREATE TABLE analyses (
  id SERIAL PRIMARY KEY,
  user_id INTEGER,
  idea TEXT NOT NULL,
  language VARCHAR(50) DEFAULT 'English',
  result TEXT NOT NULL,
  model_used VARCHAR(100),
  response_time_ms FLOAT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User feedback
CREATE TABLE feedbacks (
  id SERIAL PRIMARY KEY,
  analysis_id INTEGER,
  rating INTEGER CHECK (rating >= 1 AND rating <= 5),
  comment TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics events
CREATE TABLE analytics (
  id SERIAL PRIMARY KEY,
  user_id INTEGER,
  event VARCHAR(100) NOT NULL,
  metadata TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Indexes

```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_analyses_user_id ON analyses(user_id);
CREATE INDEX idx_analyses_created_at ON analyses(created_at);
CREATE INDEX idx_analytics_user_id ON analytics(user_id);
CREATE INDEX idx_analytics_event ON analytics(event);
```

---

## Caching Strategy

### Cache Layers

1. **Query Cache** (Redis)
   - Store: Analysis results by `hash(idea):language`
   - TTL: 24 hours
   - Key pattern: `analysis:{hash}:{language}`

2. **Session Cache** (Redis)
   - Store: User JWT tokens & session data
   - TTL: 30 minutes (from JWT expiry)

3. **API Response Cache** (Browser)
   - Store: GET requests in browser cache
   - TTL: 1 hour (Cache-Control header)

### Cache Hit Rates Target
- Analysis cache: 40-60% (users reanalyze similar ideas)
- Session cache: 95%+ (avoid frequent DB queries)

---

## Security Architecture

### Authentication Flow

```
User Login
    ↓
POST /api/auth/login
    ↓
Validate credentials (bcrypt hash check)
    ↓
Generate JWT (claims: email, exp, iat)
    ↓
Return access_token
    ↓
Client stores token in localStorage
    ↓
All requests include: Authorization: Bearer {token}
    ↓
Middleware decodes & validates JWT
    ↓
Attach user context to request
```

### Password Security
- **Algorithm**: Bcrypt (rounds=12)
- **Comparison**: Constant-time verification
- **Reset**: Via email link with time-limited token

### API Security
- **Rate Limiting**: 100 requests/minute per IP
- **CORS**: Whitelist trusted origins only
- **HTTPS**: TLS 1.2+ enforced
- **CSRF**: SameSite cookies (implicit in JWT)

---

## Groq LLM Integration

### Request Flow

```
Client Request (idea + language)
    ↓
Check Redis cache
    ↓
Cache Miss? → Call Groq API
    ↓
Stream response from LLM
    ↓
Save to PostgreSQL (analysis table)
    ↓
Cache result (24h TTL)
    ↓
Return to client
```

### Model Selection
- **Model**: Llama-3.1-8B-Instant
- **Temperature**: 0.4 (balanced creativity & consistency)
- **Max Tokens**: 2000 (sufficient for detailed analysis)
- **Cost**: ~$0.05-0.10 per request

### Error Handling
- **API Down**: Return cached result if available
- **Rate Limited**: Queue request, retry with backoff
- **Invalid Input**: Return 400 with details

---

## Performance Optimization

### Query Optimization
- Connection pooling (SQLAlchemy)
- Query result caching
- Index on frequently filtered columns
- Lazy loading relations

### Network Optimization
- Gzip compression (built-in FastAPI)
- CDN for static assets
- HTTP/2 multiplexing (Nginx/ALB)

### Application Optimization
- Async/await for I/O operations
- Background tasks for emails (Celery-ready)
- Connection pooling for external APIs

### Benchmarks
- API response: <200ms (cached)
- API response: <2s (Groq API call)
- PDF generation: <500ms
- Email sending: <100ms (async)

---

## Deployment Architecture

### Development
- Python venv
- SQLite or local PostgreSQL
- Local Redis (optional)
- Uvicorn with auto-reload

### Staging
- Docker Compose (all services)
- PostgreSQL container
- Redis container
- Nginx reverse proxy

### Production
```
┌─────────────────────────────────────────────────┐
│           AWS Load Balancer (ALB)              │
│         with SSL/TLS Termination               │
└────────┬────────────────────────────┬──────────┘
         │                            │
┌────────▼──────────┐        ┌────────▼──────────┐
│  ECS Task (App)   │        │ ECS Task (App)    │
│  Port 8000        │        │ Port 8000         │
└────────┬──────────┘        └────────┬──────────┘
         │                            │
         └──────────┬─────────────────┘
                    │
         ┌──────────┴────────────┐
         │                       │
┌────────▼─────────┐   ┌────────▼──────┐
│  RDS PostgreSQL  │   │ ElastiCache   │
│  (Multi-AZ)      │   │   Redis       │
└──────────────────┘   └───────────────┘
```

---

## Scalability Considerations

### Current Limits
- Single app instance: ~1000 concurrent users
- Single PostgreSQL: 10k queries/sec
- Single Redis: 100k operations/sec

### Scaling Strategy
1. **Horizontal** (add app instances)
   - Use load balancer to distribute traffic
   - Stateless app design (session in DB/Redis)

2. **Vertical** (larger machines)
   - Increase RDS instance size
   - Upgrade Redis tier

3. **Database Sharding**
   - Partition by user_id if scale > 100M records
   - Read replicas for analytics queries

---

## Monitoring & Alerting

### Key Metrics
- API response time (p50, p95, p99)
- Error rate (4xx, 5xx)
- Database connections & slow queries
- Cache hit ratio
- Groq API latency

### Alert Thresholds
- Response time > 5s: Warning
- Error rate > 1%: Alert
- Database CPU > 80%: Notify
- Cache hit ratio < 20%: Investigate

---

## Disaster Recovery Plan

| Scenario | RTO | RPO | Recovery |
|----------|-----|-----|----------|
| App crash | 5 min | 0 | Auto-restart (docker) |
| DB down | 30 min | 5 min | RDS failover |
| Redis down | 1 min | N/A | Clear cache, restart |
| Region down | 1 hour | 1 hour | Failover to DR region |
| Data corruption | 1 day | 1 day | Restore from backup |

---

## Future Enhancements

- [ ] Streaming responses with Server-Sent Events (SSE)
- [ ] WebSocket support for real-time collaboration
- [ ] GraphQL API alternative
- [ ] Machine learning model training on feedback
- [ ] Multi-model support (OpenAI, Claude, etc.)
- [ ] Advanced analytics dashboard
- [ ] API key management UI

---

**Last Updated**: February 2026  
**Version**: 2.0.0 (Enterprise Edition)
