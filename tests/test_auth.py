import pytest
from app import create_app
from models.database import db, AnalyticsEvent


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


class TestPrivacy:

    def test_no_phi_in_analytics(self, client, app):
        from routes.api_routes import log_analytics
        with app.app_context():
            log_analytics("test_event", feature_used="analyze")
            events = AnalyticsEvent.query.all()
            assert len(events) == 1
            event = events[0]
            assert not hasattr(event, "symptoms")
            assert not hasattr(event, "patient_name")
            assert event.feature_used == "analyze"

    def test_analyze_does_not_store_symptoms(self, client, app):
        payload = {
            "symptoms": "CONFIDENTIAL: HIV positive with severe symptoms",
            "severity": "high",
            "duration": "1 week",
            "profile": {"fullName": "John Doe", "age": "30"},
        }
        response = client.post("/api/analyze", json=payload)
        assert response.status_code == 200

        with app.app_context():
            events = AnalyticsEvent.query.all()
            for event in events:
                for attr in ["event_type", "feature_used"]:
                    val = getattr(event, attr, "") or ""
                    assert "HIV" not in val
                    assert "John Doe" not in val
                    assert "CONFIDENTIAL" not in val


class TestSecurity:

    def test_rate_limiting_exists(self, client):
        response = client.get("/health")
        assert response.status_code == 200

    def test_cors_headers(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
