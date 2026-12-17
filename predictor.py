"""Model inference, input validation, and explainability utilities for PhishGuard AI."""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

import joblib
import numpy as np

from config import INV_LABEL_MAPPING, MODEL_PATH, SUSPICIOUS_PATTERNS
from preprocess import clean_text, validate_message_input


class ModelNotAvailableError(FileNotFoundError):
    """Raised when the trained PhishGuard AI pipeline artifact is missing or unreadable."""


def load_trained_pipeline(model_path: Path = MODEL_PATH):
    """Load the saved Joblib ML pipeline from disk."""
    model_path = Path(model_path)
    if not model_path.exists():
        raise ModelNotAvailableError(
            f"Trained model not found at '{model_path}'. Run `python train_model.py` first."
        )
    try:
        return joblib.load(model_path)
    except Exception as exc:
        raise ModelNotAvailableError(
            f"Failed to load trained model from '{model_path}': {exc}"
        ) from exc


def detect_suspicious_indicators(text: str) -> list[dict[str, Any]]:
    """Identify rule-based textual risk indicators (distinct from ML model probability)."""
    indicators: list[dict[str, Any]] = []
    for rule in SUSPICIOUS_PATTERNS:
        matches: list[dict[str, Any]] = []
        seen_phrases: set[str] = set()
        for pattern in rule["patterns"]:
            for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                phrase = match.group(0).strip()
                if not phrase:
                    continue
                matches.append(
                    {
                        "phrase": phrase,
                        "start": match.start(),
                        "end": match.end(),
                    }
                )
                seen_phrases.add(phrase.lower())

        if matches:
            indicators.append(
                {
                    "category": rule["category"],
                    "severity": rule["severity"],
                    "description": rule["description"],
                    "matched_phrases": sorted(seen_phrases),
                    "spans": matches,
                }
            )
    return indicators


def build_safe_highlighted_html(text: str, indicators: list[dict[str, Any]]) -> str:
    """Escape untrusted user text and wrap matched indicator spans in safe <mark> tags."""
    raw_spans: list[tuple[int, int, str, str]] = []
    for item in indicators:
        for span in item.get("spans", []):
            raw_spans.append(
                (span["start"], span["end"], item["severity"], item["category"])
            )

    if not raw_spans:
        escaped = html.escape(text, quote=True).replace("\n", "<br>")
        return escaped

    # Sort by start ascending, then longer span first; keep non-overlapping spans
    raw_spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    merged: list[tuple[int, int, str, str]] = []
    last_end = 0
    for start, end, severity, category in raw_spans:
        if start < last_end:
            continue
        merged.append((start, end, severity, category))
        last_end = end

    parts: list[str] = []
    cursor = 0
    for start, end, severity, category in merged:
        if start > cursor:
            parts.append(html.escape(text[cursor:start], quote=True))
        safe_phrase = html.escape(text[start:end], quote=True)
        safe_category = html.escape(category, quote=True)
        sev_class = "high" if severity == "high" else "medium"
        parts.append(
            f'<mark class="pg-mark pg-mark-{sev_class}" title="{safe_category}">'
            f"{safe_phrase}</mark>"
        )
        cursor = end

    if cursor < len(text):
        parts.append(html.escape(text[cursor:], quote=True))

    return "".join(parts).replace("\n", "<br>")


def extract_top_model_tokens(pipeline, text: str, top_k: int = 6) -> list[dict[str, Any]]:
    """Extract top positive (suspicious-leaning) TF-IDF tokens present in the input message."""
    try:
        tfidf = pipeline.named_steps.get("tfidf")
        clf = pipeline.named_steps.get("classifier")
        if tfidf is None or clf is None:
            return []

        cleaned = clean_text(text)
        vec = tfidf.transform([cleaned])
        indices = vec.nonzero()[1]
        if len(indices) == 0:
            return []

        feature_names = tfidf.get_feature_names_out()
        weights = vec.data

        if hasattr(clf, "coef_"):
            class_weights = clf.coef_[0]
        elif hasattr(clf, "feature_log_prob_") and clf.feature_log_prob_.shape[0] >= 2:
            class_weights = clf.feature_log_prob_[1] - clf.feature_log_prob_[0]
        else:
            return []

        contributions: list[dict[str, Any]] = []
        for idx, tfidf_val in zip(indices, weights):
            score = float(tfidf_val * class_weights[idx])
            contributions.append(
                {
                    "token": str(feature_names[idx]),
                    "contribution": round(score, 4),
                    "direction": "suspicious" if score > 0 else "legitimate",
                }
            )

        suspicious_tokens = sorted(
            [c for c in contributions if c["contribution"] > 0],
            key=lambda x: x["contribution"],
            reverse=True,
        )
        return suspicious_tokens[:top_k]
    except Exception:
        return []


def predict_message(
    raw_text: str,
    pipeline=None,
    model_path: Path = MODEL_PATH,
) -> dict[str, Any]:
    """Validate input, run ML prediction, extract probabilities, and generate explainability."""
    validated_text = validate_message_input(raw_text)

    if pipeline is None:
        pipeline = load_trained_pipeline(model_path)

    classes = list(getattr(pipeline, "classes_", [0, 1]))
    proba_row = pipeline.predict_proba([validated_text])[0]
    proba_map = {int(cls): float(prob) for cls, prob in zip(classes, proba_row)}

    phishing_prob = float(np.clip(proba_map.get(1, 0.0), 0.0, 1.0))
    legitimate_prob = float(np.clip(proba_map.get(0, 1.0 - phishing_prob), 0.0, 1.0))

    predicted_class = int(pipeline.predict([validated_text])[0])
    predicted_label = INV_LABEL_MAPPING.get(predicted_class, "LEGITIMATE")
    confidence = phishing_prob if predicted_class == 1 else legitimate_prob

    indicators = detect_suspicious_indicators(validated_text)
    highlighted_html = build_safe_highlighted_html(validated_text, indicators)
    top_tokens = extract_top_model_tokens(pipeline, validated_text)

    if predicted_class == 1:
        summary = (
            f"The ML classifier assigned a {phishing_prob * 100:.1f}% probability to the "
            "Phishing / Suspicious class based on learned n-gram patterns."
        )
        if indicators:
            summary += (
                f" Additionally, rule-based scanning flagged {len(indicators)} textual risk "
                "indicator category(ies) that warrant caution."
            )
    else:
        summary = (
            f"The ML classifier assigned a {legitimate_prob * 100:.1f}% probability to the "
            "Legitimate class based on learned text patterns."
        )
        if indicators:
            summary += (
                f" Note that rule-based inspection still spotted {len(indicators)} cautionary "
                "textual pattern(s); verify sender identity independently."
            )

    return {
        "predicted_class": predicted_class,
        "predicted_label": predicted_label,
        "is_suspicious": predicted_class == 1,
        "phishing_probability": round(phishing_prob, 4),
        "legitimate_probability": round(legitimate_prob, 4),
        "confidence": round(confidence, 4),
        "char_count": len(validated_text),
        "word_count": len(validated_text.split()),
        "indicators": indicators,
        "highlighted_html": highlighted_html,
        "top_model_tokens": top_tokens,
        "explanation_summary": summary,
    }
