"""
NovaCare AI - Database Layer
SQLite models for anonymous analytics and audit logging.
NO personal health information (PHI) is ever stored server-side.
"""

import os
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class AnalyticsEvent(db.Model):
    """
    Anonymous analytics event.
    Stores only aggregate behavioural data - never symptoms, names, or PHI.
    """
    __tablename__ = "analytics_events"

    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(64), nullable=False, index=True)
    session_hash = db.Column(db.String(64), nullable=True, index=True)
    user_agent_hash = db.Column(db.String(64), nullable=True)
    ip_hash = db.Column(db.String(64), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    feature_used = db.Column(db.String(64), nullable=True)
    response_time_ms = db.Column(db.Integer, nullable=True)

    def __repr__(self):
        return f"<AnalyticsEvent {self.event_type} at {self.timestamp}>"


class SystemHealthLog(db.Model):
    """System health and performance monitoring."""
    __tablename__ = "system_health_logs"

    id = db.Column(db.Integer, primary_key=True)
    check_type = db.Column(db.String(64), nullable=False)
    status = db.Column(db.String(32), nullable=False)
    details = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SystemHealthLog {self.check_type}: {self.status}>"


def init_db(app):
    """Initialise database tables."""
    db.init_app(app)
    with app.app_context():
        db.create_all()
        app.logger.info("Database tables created/verified.")


def log_analytics(event_type, session_hash=None, feature_used=None, response_time_ms=None):
    """
    Log an anonymous analytics event.
    All identifiers are hashed to prevent re-identification.
    """
    from flask import current_app, request
    import hashlib

    if not current_app.config.get("ENABLE_ANALYTICS", True):
        return

    ip_hash = None
    ua_hash = None

    if request:
        ip_raw = request.headers.get("X-Forwarded-For", request.remote_addr) or "unknown"
        ip_hash = hashlib.sha256(ip_raw.encode()).hexdigest()[:32]
        ua_raw = request.headers.get("User-Agent", "") or "unknown"
        ua_hash = hashlib.sha256(ua_raw.encode()).hexdigest()[:32]

    event = AnalyticsEvent(
        event_type=event_type,
        session_hash=session_hash,
        user_agent_hash=ua_hash,
        ip_hash=ip_hash,
        feature_used=feature_used,
        response_time_ms=response_time_ms,
    )
    db.session.add(event)
    db.session.commit()
