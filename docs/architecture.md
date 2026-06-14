# NovaCare AI - Architecture Documentation

## Overview

NovaCare AI is a privacy-first, browser-based health symptom analysis tool. It combines a static frontend (HTML/CSS/JS) with a lightweight Flask backend to provide intelligent pre-consultation health insights while ensuring **zero personal health information (PHI) is stored server-side**.

## Design Principles

1. **Privacy by Design**: All PHI lives in browser `localStorage`. The backend only receives symptoms for real-time analysis and never persists them.
2. **Transparency**: Every output includes confidence scores, source references, and explicit medical disclaimers.
3. **Responsibility**: The system detects emergency keywords and immediately directs users to call emergency services.
4. **Modularity**: Services are decoupled, testable, and replaceable.

## System Architecture

```
Client (Browser)
  index.html    login.html    symptoms.html    results.html
       |              |              |                |
       +--------------+--------------+----------------+
                      |
              script.js + style.css
                      |
                      | HTTPS
                      v
              Flask Backend (Python)
         /api/analyze    /api/health    /api/feedback
              |               |               |
              +---------------+---------------+
                      |
              Services Layer
         SymptomAnalyzer    RiskEngine    ConfidenceService
                      |
                      v
              Data Layer (SQLite - Anonymous Only)
         AnalyticsEvent    SystemHealthLog
         NO PHI. NO symptoms. NO names. NO medical data.
```

## Component Details

### Frontend
- **Pure HTML/CSS/JS**: No build step, no framework lock-in.
- **localStorage**: Profile and symptom data persisted only in the browser.
- **Responsive**: Mobile-first CSS with CSS variables for theming.

### Backend
- **Flask**: Lightweight WSGI framework.
- **Flask-Limiter**: Rate limiting to prevent abuse.
- **Flask-CORS**: Controlled cross-origin access.
- **SQLAlchemy**: ORM for anonymous analytics.

### Services
- **SymptomAnalyzer**: Rule-based engine mapping keywords to conditions.
- **RiskEngine**: Composite scoring using severity, duration, age, and comorbidities.
- **ConfidenceService**: Uncertainty quantification and hallucination detection.

## Data Flow

1. User creates profile -> stored in `localStorage`.
2. User enters symptoms -> frontend sends to `/api/analyze` via AJAX.
3. Backend analyses -> returns JSON with risk, conditions, actions.
4. Frontend renders results -> user reviews and approves.
5. Anonymous analytics event logged (event type + timing only).

## Security

- Input validation on all API endpoints.
- Hashed IP/User-Agent in analytics (SHA-256, truncated).
- Rate limiting: 200/day, 50/hour per IP.
- No file upload vulnerabilities.

## Scalability

- Stateless backend: can be horizontally scaled behind a load balancer.
- SQLite suitable for low-to-moderate traffic; PostgreSQL migration path documented.
- Static assets served via CDN in production.
