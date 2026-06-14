"""
NovaCare AI - API Routes
RESTful endpoints for symptom analysis and system health.
"""

import time
import logging
from flask import Blueprint, request, jsonify, current_app
from models.database import db, log_analytics
from services.symptom_analyzer import SymptomAnalyzer
from services.risk_engine import RiskEngine
from services.confidence_service import ConfidenceService

api_bp = Blueprint("api", __name__)
logger = logging.getLogger("novacare.api")

analyzer = SymptomAnalyzer()
risk_engine = RiskEngine()
confidence_service = ConfidenceService()


@api_bp.route("/analyze", methods=["POST"])
def analyze_symptoms():
    start_time = time.time()

    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "Invalid JSON payload."}), 400

        symptoms = data.get("symptoms", "").strip()
        severity = data.get("severity", "low").lower()
        duration = data.get("duration", "").strip()
        profile = data.get("profile", {})

        if not symptoms:
            return jsonify({"error": "Symptoms description is required."}), 400
        if severity not in ("low", "medium", "high"):
            return jsonify({"error": "Severity must be low, medium, or high."}), 400

        result = analyzer.analyze(symptoms, severity, profile)

        risk_details = risk_engine.calculate_risk_score(
            symptoms, severity, duration, profile
        )

        confidence_details = confidence_service.calculate_confidence(
            symptoms, result.conditions, result.risk_level
        )

        hallucination_check = confidence_service.detect_hallucination_risk({
            "confidence": confidence_details["score"],
            "risk_level": result.risk_level,
        })

        response = {
            "success": True,
            "analysis": {
                "risk_level": result.risk_level,
                "risk_score": risk_details["score"],
                "risk_explanation": risk_details["explanation"],
                "risk_factors": risk_details["factors"],
                "confidence": confidence_details["score"],
                "confidence_tier": confidence_details["tier"],
                "confidence_message": confidence_details["message"],
                "conditions": [
                    {
                        "name": c.name,
                        "probability": c.probability,
                        "description": c.description,
                        "sources": c.source_references,
                    }
                    for c in result.conditions
                ],
                "actions": result.actions,
                "warnings": result.warnings + [w["message"] for w in confidence_details["warnings"]],
                "disclaimer": result.disclaimer,
                "hallucination_check": hallucination_check,
            },
            "meta": {
                "processed_at": __import__("datetime").datetime.utcnow().isoformat(),
                "version": "1.0.0",
            },
        }

        elapsed_ms = int((time.time() - start_time) * 1000)
        log_analytics(
            event_type="symptom_analysis",
            feature_used="analyze",
            response_time_ms=elapsed_ms,
        )

        logger.info(f"Analysis API completed in {elapsed_ms}ms")
        return jsonify(response), 200

    except Exception as e:
        logger.exception("Analysis API error")
        return jsonify({
            "error": "An unexpected error occurred during analysis.",
            "detail": str(e) if current_app.config.get("DEBUG") else None,
        }), 500


@api_bp.route("/health", methods=["GET"])
def system_health():
    return jsonify({
        "status": "operational",
        "components": {
            "analyzer": "ok",
            "risk_engine": "ok",
            "confidence_service": "ok",
        },
        "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
    })


@api_bp.route("/feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json(force=True) or {}

    rating = data.get("rating")
    comment = data.get("comment", "").strip()

    if rating is not None and not (1 <= int(rating) <= 5):
        return jsonify({"error": "Rating must be between 1 and 5."}), 400

    log_analytics(
        event_type="user_feedback",
        feature_used=f"rating_{rating}",
    )

    logger.info(f"Feedback received: rating={rating}")
    return jsonify({"success": True, "message": "Thank you for your feedback."}), 200
