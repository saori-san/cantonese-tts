# CommunityPulse Analytics API - Deployment Guide

## Deploy to Railway (Recommended - Free Tier)

### Step 1: Create Railway Account
```bash
# Sign up at https://railway.app
# Railway gives $5/month free credit
```

### Step 2: Install Railway CLI
```bash
npm install -g @railway/cli
railway login
```

### Step 3: Deploy
```bash
cd communitypulse
railway init
railway up
```

### Step 4: Set Environment Variables
```bash
railway variables set DISCORD_BOT_TOKEN=your_bot_token
railway variables set PORT=8000
```

### Step 5: Get URL
```bash
railway domain
# Returns: https://communitypulse-api.up.railway.app
```

## Deploy to Render (Alternative)

### Using render.yaml
```yaml
services:
  - type: web
    name: communitypulse-api
    runtime: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn api_service:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: DISCORD_BOT_TOKEN
        sync: false
```

```bash
render deploy
```

## Deploy to AWS (Production)

### Using ECS + Fargate
```bash
# Build Docker image
docker build -t communitypulse-api .

# Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin $ECR_URL
docker tag communitypulse-api:latest $ECR_URL/communitypulse-api:latest
docker push $ECR_URL/communitypulse-api:latest

# Deploy to ECS
aws ecs update-service --cluster production --service communitypulse-api --force-new-deployment
```

## Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api_service.py .

EXPOSE 8000

CMD ["uvicorn", "api_service:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Build & Run
```bash
docker build -t communitypulse-api .
docker run -p 8000:8000 -e DISCORD_BOT_TOKEN=xxx communitypulse-api
```

## Self-Hosted (VPS)

### Using systemd
```bash
sudo cp systemd.service /etc/systemd/system/communitypulse.service
sudo systemctl enable communitypulse
sudo systemctl start communitypulse
```

### Using PM2 (Node.js style)
```bash
npm install -g pm2
pm2 start "uvicorn api_service:app --host 0.0.0.0 --port 8000" --name communitypulse
pm2 save
pm2 startup
```

## Database Setup (Production)

### PostgreSQL on Railway
```bash
railway add --database pgvector
railway variables set DATABASE_URL=postgresql://...
```

### Update api_service.py
```python
import os
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./local.db")
```

## Monitoring

### Health Check
```bash
curl https://your-domain.com/health
```

### Rate Limit Check
```bash
curl -H "Authorization: Bearer free_tier_key" \
  https://your-domain.com/v1/rate-limit
```

## DNS & Custom Domain

### Cloudflare
1. Add CNAME: `api.yourdomain.com` → `communitypulse-api.up.railway.app`
2. Enable SSL/TLS: Full (strict)

## SSL/TLS

Railway and Render provide SSL automatically. For self-hosted:
```bash
# Using Certbot
sudo certbot --nginx -d api.yourdomain.com
```

## Cost Breakdown

| Platform | Free Tier | Paid Tier |
|----------|-----------|-----------|
| Railway | $5/month | $5+ beyond |
| Render | Web services free | $7/month |
| AWS ECS | 750 hrs free | ~$20/month |
| VPS (DigitalOcean) | N/A | $6/month |

## Getting First Customers

### 1. Free Tier Launch
- Deploy to Railway (free)
- Post on Reddit r/discordapp
- Discord communities for bot developers

### 2. Pricing Page
- Stripe checkout for Pro/Enterprise
- Webhook handling for subscription events

### 3. Upsell Path
- Dashboard shows "Upgrade to Pro" when rate limit hit
- Email drip campaign for engaged free users

---
Deploy this → Make money → Scale
