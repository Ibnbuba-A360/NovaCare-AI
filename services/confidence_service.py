"""
NovaCare AI - Confidence Service
Computes and visualises confidence scores for analysis outputs.
Implements hallucination detection and uncertainty quantification.
"""

import logging
from typing import Dict, Any, List

logger = logging.getLogger("novacare.confidence")


class ConfidenceService:
    CONFIDENCE_THRESHOLDS = {
        "high": 80,
        "medium": 60,
        "low": 40,
    }

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def calculate_confidence(self, symptom_text: str, matched_conditions: List[Any], risk_level: str) -> Dict[str, Any]:
        base_confidence = 60

        word_count = len(symptom_text.split())
        if word_count < 5:
            base_confidence -= 15
        elif word_count > 20:
            base_confidence += 10

        if matched_conditions:
            base_confidence += min(len(matched_conditions) * 3, 15)

        if risk_level == "high":
            base_confidence -= 5

        final_confidence = max(30, min(95, base_confidence))

        if final_confidence >= self.CONFIDENCE_THRESHOLDS["high"]:
            tier = "high"
            message = "High confidence - symptom pattern closely matches known conditions."
        elif final_confidence >= self.CONFIDENCE_THRESHOLDS["medium"]:
            tier = "medium"
            message = "Moderate confidence - results are plausible but broader diagnostic uncertainty exists."
        else:
            tier = "low"
            message = "Low confidence - symptoms are non-specific or poorly described. Please consult a professional."

        warnings = []
        if final_confidence < 60:
            warnings.append({
                "type": "low_confidence",
                "message": (
                    "The system has low confidence in these results. "
                    "This may be due to vague symptom descriptions or rare symptom combinations. "
                    "Always verify with a healthcare professional."
                ),
                "severity": "warning",
            })

        if len(matched_conditions) == 0 or matched_conditions[0].name == "General Systemic Illness":
            warnings.append({
                "type": "non_specific",
                "message": (
                    "Your symptoms are non-specific. The system could not match them "
                    "to a well-defined condition pattern. A medical professional can provide better guidance."
                ),
                "severity": "info",
            })

        self.logger.info(f"Confidence calculated: {final_confidence}% ({tier})")

        return {
            "score": final_confidence,
            "tier": tier,
            "message": message,
            "warnings": warnings,
            "visual_color": self._get_visual_color(final_confidence),
        }

    def _get_visual_color(self, score: int) -> str:
        if score >= 80:
            return "#3a9e72"
        elif score >= 60:
            return "#e8a020"
        else:
            return "#d94f4f"

    def detect_hallucination_risk(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        risk_flags = []

        if analysis_result.get("confidence", 100) < 50:
            risk_flags.append({
                "flag": "unsupported_inference",
                "description": "Low confidence suggests inference may not be well-grounded.",
            })

        if analysis_result.get("risk_level") == "high" and analysis_result.get("confidence", 0) < 70:
            risk_flags.append({
                "flag": "risk_confidence_mismatch",
                "description": "High risk with moderate confidence - requires human review.",
            })

        return {
            "hallucination_risk": "elevated" if risk_flags else "low",
            "flags": risk_flags,
            "recommendation": (
                "Please review these results critically and consult a healthcare professional "
                "before making any medical decisions."
            ),
        }
