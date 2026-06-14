# NovaCare AI - Deployment Guide

## Quick Start (Local)

```bash
# 1. Clone repository
git clone https://github.com/yourusername/novacare-ai.git
cd novacare-ai

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your settings

# 5. Run
flask run
```

Visit `http://localhost:5000`.

## Docker Deployment

```bash
docker build -t novacare-ai .
docker run -p 5000:5000 --env-file .env novacare-ai
```

## Render Deployment

1. Push code to GitHub.
2. Create new Web Service on Render.
3. Connect GitHub repository.
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `gunicorn app:create_app()`
6. Add environment variables from `.env.example`.
7. Deploy.

## Railway Deployment

```bash
railway login
railway init
railway up
railway variables set SECRET_KEY=...
```

## Production Checklist

- [ ] Change `SECRET_KEY` to a cryptographically secure random string.
- [ ] Set `FLASK_ENV=production`.
- [ ] Use PostgreSQL instead of SQLite for analytics.
- [ ] Enable HTTPS.
- [ ] Set `ALLOWED_ORIGINS` to your domain.
- [ ] Configure Redis for rate limiting.
- [ ] Set up log aggregation.
- [ ] Run database migrations if schema changes.

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SECRET_KEY` | Yes | Flask secret key |
| `DATABASE_URL` | No | Database URI (default: SQLite) |
| `ALLOWED_ORIGINS` | No | CORS origins |
| `ENABLE_ANALYTICS` | No | Toggle analytics |
| `RATELIMIT_STORAGE_URI` | No | Rate limit backend |

## Monitoring

- Health check: `GET /health`
- API health: `GET /api/health`
- Logs: `docker logs <container>` or Render/Railway dashboard.
