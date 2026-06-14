"""
NovaCare AI - Symptom Analyzer
Rule-based clinical reasoning engine with keyword extraction.
All logic runs server-side; no PHI is logged or stored.
"""

import re
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger("novacare.analyzer")


@dataclass
class ConditionMatch:
    name: str
    probability: str
    description: str
    source_references: List[str]


@dataclass
class AnalysisResult:
    risk_level: str
    confidence: int
    conditions: List[ConditionMatch]
    actions: List[str]
    warnings: List[str]
    disclaimer: str


class SymptomAnalyzer:
    """
    Clinical pattern-matching engine.
    Maps symptom keywords to possible conditions with probability estimates.
    """

    CONDITION_MAP = [
        {
            "keywords": ["headache", "migraine", "head pain", "throbbing", "head"],
            "conditions": [
                ConditionMatch("Tension Headache", "72%", "Most common headache type; often stress-related.", ["Keyword: headache", "Pattern: stress-related"]),
                ConditionMatch("Migraine", "18%", "Intense, often one-sided pain with possible nausea.", ["Keyword: throbbing", "Pattern: unilateral"]),
                ConditionMatch("Sinusitis", "10%", "Inflamed sinuses causing pressure around eyes/forehead.", ["Keyword: facial pressure"]),
            ],
            "base_risk": "low",
            "base_confidence": 74,
            "actions": [
                "Rest in a quiet, dark room and stay well hydrated.",
                "Try an over-the-counter pain reliever (e.g. ibuprofen or paracetamol) if not contraindicated.",
                "Track headache frequency - if occurring more than 15 days/month, consult a GP.",
                "Seek urgent care if headache is sudden and extremely severe ('thunderclap').",
            ],
        },
        {
            "keywords": ["fever", "temperature", "chills", "sweating", "hot"],
            "conditions": [
                ConditionMatch("Viral Infection (URTI)", "60%", "Common cold/flu-like illness causing elevated temperature.", ["Keyword: fever", "Pattern: viral"]),
                ConditionMatch("Influenza (Flu)", "25%", "Respiratory illness with fever, body aches, fatigue.", ["Keyword: chills", "Pattern: systemic"]),
                ConditionMatch("Bacterial Infection", "15%", "May require antibiotic treatment; needs GP assessment.", ["Keyword: high fever", "Pattern: bacterial"]),
            ],
            "base_risk": "medium",
            "base_confidence": 68,
            "actions": [
                "Rest and drink plenty of fluids to stay hydrated.",
                "Monitor temperature every 4-6 hours.",
                "Use paracetamol or ibuprofen to manage fever if above 38.5C.",
                "Consult a doctor if fever persists more than 3 days or exceeds 39.5C.",
            ],
        },
        {
            "keywords": ["cough", "throat", "sore", "swallow", "tonsil"],
            "conditions": [
                ConditionMatch("Pharyngitis (Sore Throat)", "55%", "Inflammation of the pharynx, often viral.", ["Keyword: sore throat"]),
                ConditionMatch("Tonsillitis", "28%", "Inflammation of the tonsils; can be bacterial or viral.", ["Keyword: tonsil", "Pattern: exudate"]),
                ConditionMatch("Laryngitis", "17%", "Inflammation of the voice box, causing hoarseness.", ["Keyword: hoarseness"]),
            ],
            "base_risk": "low",
            "base_confidence": 71,
            "actions": [
                "Gargle with warm salt water 3-4 times daily for relief.",
                "Stay hydrated and rest your voice if hoarse.",
                "Throat lozenges may soothe discomfort.",
                "See a GP if symptoms last more than 7 days or you develop difficulty swallowing/breathing.",
            ],
        },
        {
            "keywords": ["chest", "breath", "breathing", "palpitation", "heart", "tight"],
            "conditions": [
                ConditionMatch("Anxiety / Panic Attack", "40%", "Chest tightness and breathlessness often linked to stress.", ["Keyword: chest tightness", "Pattern: situational"]),
                ConditionMatch("Costochondritis", "30%", "Inflammation of rib cartilage causing sharp chest pain.", ["Keyword: localized pain"]),
                ConditionMatch("Cardiac Event (Urgent)", "30%", "Must be ruled out immediately in acute chest pain.", ["Keyword: chest pain", "Pattern: cardiac risk"]),
            ],
            "base_risk": "high",
            "base_confidence": 58,
            "actions": [
                "SEEK EMERGENCY MEDICAL CARE IMMEDIATELY if pain is crushing, radiates to arm/jaw, or is accompanied by sweating.",
                "Call emergency services (112 / 999 / 911) without delay for sudden severe chest pain.",
                "If anxiety-related: practise slow, diaphragmatic breathing.",
                "Do not self-diagnose chest pain - always get a medical evaluation.",
            ],
        },
        {
            "keywords": ["stomach", "nausea", "vomit", "diarrhea", "diarrhoea", "abdomen", "gut", "bowel"],
            "conditions": [
                ConditionMatch("Gastroenteritis", "50%", "Stomach flu - viral or bacterial gut infection.", ["Keyword: vomiting", "Pattern: infectious"]),
                ConditionMatch("Irritable Bowel Syndrome", "30%", "Chronic condition causing cramping and altered bowel habits.", ["Keyword: chronic", "Pattern: functional"]),
                ConditionMatch("Food Poisoning", "20%", "Rapid onset of nausea/vomiting after eating contaminated food.", ["Keyword: food", "Pattern: acute onset"]),
            ],
            "base_risk": "medium",
            "base_confidence": 66,
            "actions": [
                "Rest your gut - start with clear fluids, then bland foods (BRAT diet).",
                "Use oral rehydration salts to replace electrolytes.",
                "Avoid dairy, fatty, or spicy foods until symptoms resolve.",
                "See a doctor if symptoms include blood in stool, severe pain, or dehydration signs.",
            ],
        },
        {
            "keywords": ["rash", "skin", "itch", "itchy", "hive", "swelling", "red", "blister"],
            "conditions": [
                ConditionMatch("Contact Dermatitis", "45%", "Skin reaction to an irritant or allergen.", ["Keyword: rash", "Pattern: contact"]),
                ConditionMatch("Urticaria (Hives)", "35%", "Raised, itchy welts; often allergic in origin.", ["Keyword: itchy welts"]),
                ConditionMatch("Eczema Flare", "20%", "Chronic inflammatory skin condition with itchy patches.", ["Keyword: chronic", "Pattern: atopic"]),
            ],
            "base_risk": "low",
            "base_confidence": 70,
            "actions": [
                "Avoid the suspected trigger and apply a fragrance-free moisturiser.",
                "A cool compress can relieve itching.",
                "Over-the-counter antihistamines may reduce allergic reactions.",
                "See a GP if the rash spreads rapidly, blisters, or is accompanied by facial swelling or difficulty breathing (anaphylaxis - call emergency services).",
            ],
        },
    ]

    DEFAULT_RESULT = {
        "conditions": [
            ConditionMatch("General Systemic Illness", "45%", "Non-specific symptoms may indicate a viral or stress-related condition.", ["Pattern: non-specific"]),
            ConditionMatch("Fatigue Syndrome", "35%", "Persistent tiredness affecting daily function.", ["Pattern: fatigue"]),
            ConditionMatch("Dehydration", "20%", "Inadequate fluid intake causing systemic symptoms.", ["Pattern: fluid deficit"]),
        ],
        "base_risk": "low",
        "base_confidence": 60,
        "actions": [
            "Maintain adequate hydration - aim for 8 glasses of water daily.",
            "Ensure 7-9 hours of quality sleep per night.",
            "Track your symptoms for 48-72 hours and note any changes.",
            "Schedule a GP appointment if symptoms persist or worsen.",
        ],
    }

    EMERGENCY_KEYWORDS = [
        "chest pain", "can't breathe", "unconscious", "severe bleeding",
        "suicide", "overdose", "stroke", "seizure", "anaphylaxis",
    ]

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def analyze(self, symptom_text: str, severity: str, profile: Optional[Dict] = None) -> AnalysisResult:
        start_time = __import__("time").time()
        symptom_lower = symptom_text.lower()

        emergency_detected = any(kw in symptom_lower for kw in self.EMERGENCY_KEYWORDS)
        if emergency_detected:
            return self._emergency_response()

        matched_entry = None
        for entry in self.CONDITION_MAP:
            if any(kw in symptom_lower for kw in entry["keywords"]):
                matched_entry = entry
                break

        if matched_entry is None:
            matched_entry = self.DEFAULT_RESULT

        risk = matched_entry["base_risk"]
        confidence = matched_entry["base_confidence"]

        if severity == "high":
            if risk == "low":
                risk = "medium"
                confidence = min(confidence + 5, 95)
            elif risk == "medium":
                risk = "high"
                confidence = min(confidence + 3, 95)

        if profile and profile.get("age"):
            try:
                age = int(profile["age"])
                if age > 65 or age < 5:
                    if risk == "low":
                        risk = "medium"
            except (ValueError, TypeError):
                pass

        warnings = []
        if confidence < 65:
            warnings.append(
                "Confidence is moderate. These results are based on limited pattern matching. "
                "Please consult a healthcare professional for accurate diagnosis."
            )
        if risk == "high":
            warnings.append(
                "High-risk symptoms detected. This tool cannot replace emergency medical evaluation. "
                "If you feel unsafe, call emergency services immediately."
            )

        result = AnalysisResult(
            risk_level=risk,
            confidence=confidence,
            conditions=matched_entry["conditions"],
            actions=matched_entry["actions"],
            warnings=warnings,
            disclaimer=(
                "This analysis is generated by an AI pattern-matching system and is for "
                "informational purposes only. It does not constitute medical advice, diagnosis, "
                "or treatment. Always consult a qualified healthcare professional."
            ),
        )

        elapsed = int((__import__("time").time() - start_time) * 1000)
        self.logger.info(f"Analysis completed in {elapsed}ms. Risk={risk}, Confidence={confidence}")

        return result

    def _emergency_response(self) -> AnalysisResult:
        return AnalysisResult(
            risk_level="high",
            confidence=95,
            conditions=[
                ConditionMatch(
                    "Emergency Symptoms Detected",
                    "N/A",
                    "Your reported symptoms may indicate a life-threatening condition.",
                    ["Pattern: emergency keyword match"],
                ),
            ],
            actions=[
                "CALL EMERGENCY SERVICES IMMEDIATELY (999 / 112 / 911).",
                "Do not drive yourself. Call an ambulance or ask someone to take you.",
                "Stay calm and follow the dispatcher's instructions.",
                "This tool cannot provide further analysis for emergency symptoms.",
            ],
            warnings=[
                "EMERGENCY OVERRIDE: The system has detected keywords associated with critical medical events.",
            ],
            disclaimer="This is an emergency alert. Seek immediate professional medical attention.",
        )

    def extract_keywords(self, text: str) -> List[str]:
        tokens = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        medical_keywords = set()
        for entry in self.CONDITION_MAP:
            for kw in entry["keywords"]:
                medical_keywords.update(kw.split())
        return [t for t in tokens if t in medical_keywords]
