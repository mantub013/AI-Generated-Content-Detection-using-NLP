import os
import sys
import pickle
import numpy as np

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.preprocess import clean_text, split_sentences, TextCleaner, StylometricExtractor

# ─── Paths ────────────────────────────────────────────────────────────────────
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")

# ─── Global State ─────────────────────────────────────────────────────────────
_MODEL_CACHE = None

def _load_model():
    """Load the unified pipeline model."""
    global _MODEL_CACHE
    if _MODEL_CACHE is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")
        with open(MODEL_PATH, "rb") as f:
            _MODEL_CACHE = pickle.load(f)
    return _MODEL_CACHE


def predict_text(text: str) -> dict:
    """Predict if a text is AI or Human using the full pipeline."""
    model = _load_model()
    
    # The pipeline expects a list of raw strings
    probs      = model.predict_proba([text])[0]
    ai_prob    = float(probs[1])
    human_prob = float(probs[0])

    # ── Nuanced Labeling ────────────────────────────────────────────────────
    if ai_prob < 0.20:
        prediction = "Human-like"
    elif ai_prob < 0.50:
        prediction = "Mixed / Likely Human"
    elif ai_prob < 0.80:
        prediction = "Likely AI"
    else:
        prediction = "Strong AI Pattern"

    confidence = _confidence_label(max(ai_prob, human_prob))

    return {
        "ai_probability":    round(ai_prob    * 100, 2),
        "human_probability": round(human_prob * 100, 2),
        "prediction":        prediction,
        "confidence":        confidence,
        "raw_ai_prob":       ai_prob,
    }


def predict_sentences(text: str, overall_ai_prob: float = 0.5) -> list:
    """Predict each sentence using the contextual bias logic."""
    model = _load_model()
    sentences = split_sentences(text)
    results = []

    # Dynamic bias threshold
    if overall_ai_prob > 0.5:
        bias_threshold = 0.5 - ((overall_ai_prob - 0.5) * 0.4)
        bias_threshold = max(0.3, bias_threshold)
    elif overall_ai_prob < 0.5:
        bias_threshold = 0.5 + ((0.5 - overall_ai_prob) * 0.2)
        bias_threshold = min(0.7, bias_threshold)
    else:
        bias_threshold = 0.5

    # Batch predict for speed
    if sentences:
        try:
            # Note: pipeline handles cleaning
            all_probs = model.predict_proba(sentences)
        except Exception:
            all_probs = [[0.5, 0.5]] * len(sentences)

        for i, sent in enumerate(sentences):
            ai_p = float(all_probs[i][1])
            hu_p = float(all_probs[i][0])
            
            results.append({
                "sentence":   sent,
                "ai_prob":    round(ai_p  * 100, 2),
                "human_prob": round(hu_p  * 100, 2),
                "label":      "ai" if ai_p >= bias_threshold else "human",
                "confidence": _confidence_label(max(ai_p, hu_p)),
            })

    return results


def _confidence_label(prob: float) -> str:
    """Map probability to a human-readable confidence label."""
    if prob >= 0.95: return "Very High"
    if prob >= 0.85: return "High"
    if prob >= 0.70: return "Moderate"
    return "Low"


def model_is_ready() -> bool:
    """Check if the model file exists."""
    return os.path.exists(MODEL_PATH)
