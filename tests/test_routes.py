import pytest
from app import create_app


@pytest.fixture
def app():
    app = create_app("testing")
    return app


@pytest.fixture
def client(app):
    return app.test_client()


class TestMainRoutes:

    def test_index_page(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_login_page(self, client):
        response = client.get("/login")
        assert response.status_code == 200

    def test_symptoms_page(self, client):
        response = client.get("/symptoms")
        assert response.status_code == 200

    def test_results_page(self, client):
        response = client.get("/results")
        assert response.status_code == 200

    def test_health_endpoint(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "healthy"


class TestAPIRoutes:

    def test_analyze_valid_payload(self, client):
        payload = {
            "symptoms": "headache and nausea",
            "severity": "medium",
            "duration": "2 days",
            "profile": {"age": "25", "gender": "Female"},
        }
        response = client.post("/api/analyze", json=payload)
        assert response.status_code == 200
        data = response.get_json()
        assert data["success"] is True
        assert "analysis" in data

    def test_analyze_missing_symptoms(self, client):
        payload = {"severity": "low"}
        response = client.post("/api/analyze", json=payload)
        assert response.status_code == 400

    def test_analyze_invalid_severity(self, client):
        payload = {"symptoms": "cough", "severity": "extreme"}
        response = client.post("/api/analyze", json=payload)
        assert response.status_code == 400

    def test_system_health(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "operational"

    def test_feedback_valid(self, client):
        payload = {"rating": 4, "comment": "Very helpful"}
        response = client.post("/api/feedback", json=payload)
        assert response.status_code == 200
        data = response.get_json()
        assert data["success"] is True

    def test_feedback_invalid_rating(self, client):
        payload = {"rating": 10}
        response = client.post("/api/feedback", json=payload)
        assert response.status_code == 400
