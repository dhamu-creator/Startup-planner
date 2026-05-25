# Production Deployment Guide

This guide covers deploying Startup Planner AI to production environments.

## Prerequisites

- Docker & Docker Compose
- PostgreSQL 15+
- Redis 7+
- Groq API Key
- Stripe API Keys
- SMTP credentials (for email)
- Domain & SSL certificate

---

## 1. Environment Setup

Copy and fill in production `.env`:

```env
# API Keys
GROQ_API_KEY=gsk_xxxxx
STRIPE_API_KEY=sk_live_xxxxx
SECRET_KEY=generate-strong-secret-key-here

# Database
DATABASE_URL=postgresql://user:password@db.example.com:5432/startup_prod

# Redis
REDIS_URL=redis://redis.example.com:6379

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=noreply@example.com
SMTP_PASSWORD=app-password-from-gmail

# Environment
ENVIRONMENT=production
DEBUG=false
ALLOWED_HOSTS=api.example.com,startup-planner.com
```

---

## 2. Database Setup

### AWS RDS PostgreSQL

1. Create RDS instance (PostgreSQL 15)
2. Enable automated backups (7 days retention minimum)
3. Enable encryption at rest
4. Create security group allowing your app server IP

### Using docker-compose (staging):

```bash
docker-compose -f docker-compose.yml up -d
```

---

## 3. Redis Setup

### AWS ElastiCache Redis

1. Create ElastiCache cluster
2. Enable encryption in transit & at rest
3. Create subnet group in same VPC as app

### Or Local Redis:

```bash
docker run -d --name redis -p 6379:6379 redis:7
```

---

## 4. Deployment Options

### Option A: AWS ECS (Recommended)

```bash
# Build image
docker build -t startup-planner:latest .

# Tag for ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker tag startup-planner:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/startup-planner:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/startup-planner:latest

# Deploy with ECS or use CloudFormation template
```

### Option B: Heroku

```bash
heroku login
heroku create startup-planner
heroku addons:create heroku-postgresql:standard-0
heroku addons:create heroku-redis:premium-0
git push heroku main
```

### Option C: DigitalOcean App Platform

1. Connect GitHub repository
2. Set environment variables
3. Deploy with auto-scaling

### Option D: Docker Compose on VPS

```bash
# SSH into server
ssh user@your-server.com

# Pull latest code
git clone https://github.com/you/startup-planner.git
cd startup-planner

# Set env variables
nano .env  # Fill in production values

# Start services
docker-compose -f docker-compose.yml up -d

# Run migrations
docker-compose exec app alembic upgrade head

# Check logs
docker-compose logs -f app
```

---

## 5. SSL/HTTPS

### Using Let's Encrypt with Nginx

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --standalone -d api.example.com

# Configure Nginx
sudo nano /etc/nginx/sites-available/startup-planner

# Add SSL configuration
server {
    listen 443 ssl http2;
    server_name api.example.com;

    ssl_certificate /etc/letsencrypt/live/api.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.example.com/privkey.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name api.example.com;
    return 301 https://$server_name$request_uri;
}
```

---

## 6. Monitoring & Logging

### Application Logging

Logs are written to `logs/` directory with JSON format using Structlog.

```bash
# View logs
tail -f logs/app.log | jq

# Search for errors
grep "ERROR" logs/app.log
```

### Health Checks

```bash
# Health endpoint
curl https://api.example.com/health

# Response
{"status": "ok", "version": "2.0.0"}
```

---

## 7. Backup Strategy

### Database Backups

```bash
# Manual backup
pg_dump -U startup_user -d startup_planner > backup.sql

# Restore
psql -U startup_user -d startup_planner < backup.sql

# Automated daily backups (cron)
0 2 * * * pg_dump -U startup_user startup_planner | gzip > /backups/startup_$(date +\%Y\%m\%d).sql.gz
```

---

## 8. Performance Monitoring

### Database Slow Queries

```sql
-- Enable query logging
ALTER SYSTEM SET log_statement = 'all';
ALTER SYSTEM SET log_min_duration_statement = 1000;  -- Log queries > 1s
SELECT pg_reload_conf();
```

### Application Metrics

Monitor with Prometheus + Grafana:

```python
# Add to app/main.py
from prometheus_client import Counter, Histogram

request_count = Counter("app_requests_total", "Total requests")
request_duration = Histogram("app_request_duration_seconds", "Request duration")
```

---

## 9. Scaling

### Horizontal Scaling

1. Use load balancer (AWS ELB, Nginx)
2. Deploy multiple app instances
3. Use shared Redis/PostgreSQL

### Vertical Scaling

- Increase server RAM/CPU for RDS
- Use Redis cluster for higher throughput

---

## 10. Disaster Recovery

1. **Automated backups**: Daily database backups to S3
2. **Multi-region replication**: Setup read replicas in different regions
3. **CDN**: Use CloudFront for static assets
4. **Health monitoring**: Set up alerts for API downtime

---

## Checklist Before Going Live

- [ ] All environment variables set in production
- [ ] HTTPS/SSL enabled
- [ ] Database backups configured
- [ ] Redis replication enabled
- [ ] Monitoring & logging set up
- [ ] Rate limiting configured
- [ ] Error tracking enabled (Sentry)
- [ ] Load testing completed
- [ ] Security audit done
- [ ] Documentation updated

---

For support, contact: support@startup-planner.com
