import pytest
from services.symptom_analyzer import SymptomAnalyzer, AnalysisResult


@pytest.fixture
def analyzer():
    return SymptomAnalyzer()


class TestSymptomAnalyzer:

    def test_headache_analysis(self, analyzer):
        result = analyzer.analyze("I have a bad headache", "low")
        assert isinstance(result, AnalysisResult)
        assert result.risk_level == "low"
        assert result.confidence == 74
        assert any("Tension Headache" in c.name for c in result.conditions)

    def test_fever_analysis(self, analyzer):
        result = analyzer.analyze("fever and chills", "medium")
        assert result.risk_level == "high"
        assert any("Viral" in c.name for c in result.conditions)

    def test_emergency_override(self, analyzer):
        result = analyzer.analyze("severe chest pain can't breathe", "high")
        assert result.risk_level == "high"
        assert "Emergency" in result.conditions[0].name

    def test_default_fallback(self, analyzer):
        result = analyzer.analyze("feeling strange and dizzy", "low")
        assert result.risk_level == "low"
        assert any("General" in c.name for c in result.conditions)

    def test_high_severity_bump(self, analyzer):
        result = analyzer.analyze("headache", "high")
        assert result.risk_level == "medium"

    def test_age_adjustment(self, analyzer):
        profile = {"age": "70"}
        result = analyzer.analyze("headache", "low", profile)
        assert result.risk_level == "medium"

    def test_extract_keywords(self, analyzer):
        keywords = analyzer.extract_keywords("I have a headache and fever")
        assert "headache" in keywords
        assert "fever" in keywords


class TestConfidenceService:

    def test_high_confidence(self):
        from services.confidence_service import ConfidenceService
        cs = ConfidenceService()
        result = cs.calculate_confidence(
            "severe headache with nausea and light sensitivity",
            [],
            "medium",
        )
        assert result["score"] > 60

    def test_low_confidence_warning(self):
        from services.confidence_service import ConfidenceService
        cs = ConfidenceService()
        result = cs.calculate_confidence("ok", [], "low")
        assert result["tier"] == "low"
        assert len(result["warnings"]) > 0

    def test_hallucination_detection(self):
        from services.confidence_service import ConfidenceService
        cs = ConfidenceService()
        check = cs.detect_hallucination_risk({"confidence": 45, "risk_level": "high"})
        assert check["hallucination_risk"] == "elevated"
