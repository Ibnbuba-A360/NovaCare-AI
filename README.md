# NovaCare AI - Smart Symptom Analysis

> **AI-Powered Pre-Consultation Health Assistant**
> Understand your symptoms before you see a doctor. 100% private. Browser-based. No data upload.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)

---

## Problem

Every day, millions of people experience symptoms and don't know:
- Whether they need urgent care
- What conditions might be associated
- What questions to ask their doctor
- How to track their symptoms effectively

Existing tools are either too generic, require uploading sensitive health data to remote servers, or fail to consider personal medical history.

## Solution

NovaCare AI is a **privacy-first, browser-based symptom analysis tool** that:

- Keeps your data on your device - all health data stored in `localStorage`, never uploaded
- Considers your full profile - age, gender, conditions, allergies, medications
- Provides clear risk levels - Low / Medium / High with explanations
- Shows confidence scores - so you know how much to trust the result
- Gives actionable next steps - from self-care to emergency guidance
- Works on any device - fully responsive, mobile-first design

## Architecture

```
Frontend (HTML/CSS/JS) -> localStorage (PHI)
         |
    AJAX to Flask API
         |
   SymptomAnalyzer + RiskEngine + ConfidenceService
         |
   Anonymous Analytics Only (SQLite)
```

**Key principle**: The backend analyses symptoms in real-time but **never stores them**.

## Quick Start

### Prerequisites
- Python 3.12+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/novacare-ai.git
cd novacare-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run the application
flask run
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

## Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=services --cov=routes --cov-report=html
```

## Docker

```bash
# Build and run
docker-compose up -d

# Or manually
docker build -t novacare-ai .
docker run -p 5000:5000 novacare-ai
```

## Deployment

### Render
1. Connect your GitHub repo to Render
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `gunicorn app:create_app()`
4. Add environment variables

### Railway
```bash
railway login
railway init
railway up
```

See [docs/deployment.md](docs/deployment.md) for full details.

## Project Structure

```
novacare-ai/
├── app.py                    # Flask application factory
├── config.py                 # Environment configuration
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
├── Dockerfile               # Container image
├── docker-compose.yml       # Local orchestration
├── services/                # Business logic
│   ├── symptom_analyzer.py  # Pattern-matching engine
│   ├── risk_engine.py       # Risk scoring
│   └── confidence_service.py # Uncertainty quantification
├── models/                  # Database models
│   └── database.py          # SQLite + SQLAlchemy
├── routes/                  # Flask blueprints
│   ├── main_routes.py       # Page routes
│   └── api_routes.py        # API endpoints
├── templates/               # Jinja2 HTML templates
│   ├── index.html
│   ├── login.html
│   ├── symptoms.html
│   └── results.html
├── static/                  # CSS, JS, assets
│   ├── css/style.css
│   └── js/app.js
├── tests/                   # Test suite
│   ├── test_analyzer.py
│   ├── test_routes.py
│   └── test_auth.py
├── docs/                    # Documentation
│   ├── architecture.md
│   ├── deployment.md
│   └── responsible_ai.md
└── README.md
```

## Medical Disclaimer

**NovaCare AI is an informational tool only.** It does not provide medical advice, diagnosis, or treatment. All outputs are generated from pattern matching and carry significant uncertainty. Always consult a qualified healthcare provider for any medical concerns. In an emergency, call **999 / 112 / 911** immediately.

## Responsible AI

- **Privacy**: Zero PHI stored server-side. All personal data in browser `localStorage`.
- **Transparency**: Confidence scores and source citations on every output.
- **Human-in-the-Loop**: Users review and approve all outputs.
- **Emergency Detection**: Automatic override for life-threatening symptom keywords.
- **Bias Mitigation**: Regular audit of condition database for equitable representation.

See [docs/responsible_ai.md](docs/responsible_ai.md) for full details.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgements

- Design system inspired by modern healthcare UI patterns
- Fonts: [DM Sans](https://fonts.google.com/specimen/DM+Sans) & [Playfair Display](https://fonts.google.com/specimen/Playfair+Display)
- Built for the AI Health Assistant hackathon track
