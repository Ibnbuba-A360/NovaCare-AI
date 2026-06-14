"""
NovaCare AI - Flask Application
Production-ready backend for the AI Health Assistant.
"""

import os
import logging
from datetime import datetime
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import Config
from models.database import init_db, log_analytics
from services.symptom_analyzer import SymptomAnalyzer
from services.risk_engine import RiskEngine
from services.confidence_service import ConfidenceService

# Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("novacare")

# App Factory
def create_app(config_class=Config):
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_class)

    # Security & middleware
    CORS(app, resources={r"/api/*": {"origins": config_class.ALLOWED_ORIGINS}})
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"],
    )

    # Initialise database
    init_db(app)

    # Register Blueprints
    from routes.main_routes import main_bp
    from routes.api_routes import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # Error Handlers
    @app.errorhandler(404)
    def not_found(error):
        logger.warning(f"404: {request.path}")
        return render_template("index.html"), 404

    @app.errorhandler(429)
    def rate_limit(error):
        logger.warning(f"Rate limit exceeded: {get_remote_address()}")
        return jsonify({"error": "Rate limit exceeded. Please try again later."}), 429

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception("Internal server error")
        return jsonify({"error": "Internal server error. Our team has been notified."}), 500

    # Health Check
    @app.route("/health")
    def health_check():
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
        })

    # Context Processors
    @app.context_processor
    def inject_globals():
        return {
            "app_name": "NovaCare AI",
            "app_version": "1.0.0",
            "current_year": datetime.utcnow().year,
        }

    logger.info("NovaCare AI application initialised successfully.")
    return app


# Entry Point
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
