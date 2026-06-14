"""
NovaCare AI - Risk Engine
Computes and explains risk levels based on symptom severity,
duration, user demographics, and symptom patterns.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
import logging

logger = logging.getLogger("novacare.risk")


@dataclass
class RiskFactor:
    name: str
    weight: float
    description: str


class RiskEngine:
    SEVERITY_WEIGHTS = {
        "low": 0.2,
        "medium": 0.5,
        "high": 1.0,
    }

    DURATION_RISK = {
        "hours": 0.1,
        "day": 0.2,
        "days": 0.3,
        "week": 0.5,
        "weeks": 0.6,
        "month": 0.8,
        "months": 0.9,
        "year": 1.0,
    }

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_risk_score(self, symptom_text: str, severity: str, duration: str, profile: Dict[str, Any]) -> Dict[str, Any]:
        factors = []
        base_score = 0.0

        sev_weight = self.SEVERITY_WEIGHTS.get(severity.lower(), 0.3)
        factors.append(RiskFactor("Symptom Severity", sev_weight, f"Reported as {severity}"))
        base_score += sev_weight * 40

        dur_risk = 0.2
        for key, val in self.DURATION_RISK.items():
            if key in duration.lower():
                dur_risk = val
                break
        factors.append(RiskFactor("Symptom Duration", dur_risk, f"Reported: {duration}"))
        base_score += dur_risk * 25

        age_risk = 0.0
        if profile.get("age"):
            try:
                age = int(profile["age"])
                if age < 5:
                    age_risk = 0.8
                elif age < 18:
                    age_risk = 0.3
                elif age > 65:
                    age_risk = 0.7
                elif age > 80:
                    age_risk = 0.9
            except (ValueError, TypeError):
                pass
        factors.append(RiskFactor("Patient Age", age_risk, f"Age: {profile.get('age', 'unknown')}"))
        base_score += age_risk * 20

        comorbidity_risk = 0.0
        conditions = profile.get("conditions", "")
        if conditions:
            high_risk_conditions = [
                "diabetes", "hypertension", "heart", "asthma", "copd",
                "cancer", "immunocompromised", "hiv", "transplant",
            ]
            cond_lower = conditions.lower()
            matches = [c for c in high_risk_conditions if c in cond_lower]
            comorbidity_risk = min(len(matches) * 0.25, 1.0)
        factors.append(RiskFactor("Existing Conditions", comorbidity_risk, f"Conditions: {conditions or 'none'}"))
        base_score += comorbidity_risk * 15

        final_score = min(int(base_score), 100)

        if final_score >= 70:
            risk_level = "high"
        elif final_score >= 40:
            risk_level = "medium"
        else:
            risk_level = "low"

        self.logger.info(f"Risk score calculated: {final_score} ({risk_level})")

        return {
            "score": final_score,
            "level": risk_level,
            "factors": [
                {"name": f.name, "weight": f.weight, "description": f.description}
                for f in factors
            ],
            "explanation": self._generate_explanation(final_score, risk_level, factors),
        }

    def _generate_explanation(self, score: int, level: str, factors: List[RiskFactor]) -> str:
        top_factors = sorted(factors, key=lambda x: x.weight, reverse=True)[:2]
        factor_text = " and ".join([f.name for f in top_factors])

        explanations = {
            "high": (
                f"Risk score: {score}/100 (High). The combination of {factor_text} "
                f"elevates concern. Please seek medical evaluation promptly."
            ),
            "medium": (
                f"Risk score: {score}/100 (Medium). {factor_text} contribute to a "
                f"moderate risk profile. Monitor symptoms and consult a GP if they worsen."
            ),
            "low": (
                f"Risk score: {score}/100 (Low). Based on current inputs, the risk "
                f"profile is favourable. Continue self-monitoring and seek care if symptoms persist."
            ),
        }
        return explanations.get(level, "Risk assessment completed.")
