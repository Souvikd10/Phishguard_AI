"""Unit and integration tests for model loading, prediction outputs, and explainability."""

from __future__ import annotations

import pytest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from config import MODEL_PATH
from predictor import (
    ModelNotAvailableError,
    build_safe_highlighted_html,
    detect_suspicious_indicators,
    load_trained_pipeline,
    predict_message,
)
from preprocess import clean_text_series


def _build_synthetic_pipeline() -> Pipeline:
    texts = [
        "Urgent security alert verify your bank password and OTP immediately click here",
        "Congratulations you won a free lottery prize claim winnings now wire transfer",
        "Account suspended unauthorized login reset password via link below",
        "Hi team please find attached the agenda for tomorrow morning meeting",
        "Hey can we review the lecture notes at the library around 4 PM today",
        "Thank you for submitting the project documentation before the Friday deadline",
    ]
    labels = [1, 1, 1, 0, 0, 0]
    pipe = Pipeline(
        steps=[
            ("cleaner", FunctionTransformer(clean_text_series, validate=False)),
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            ("classifier", LogisticRegression(C=5.0, random_state=42)),
        ]
    )
    pipe.fit(texts, labels)
    return pipe


def test_load_trained_pipeline_missing_file_raises(tmp_path):
    with pytest.raises(ModelNotAvailableError):
        load_trained_pipeline(tmp_path / "nonexistent.joblib")


def test_predict_message_rejects_empty_and_invalid_input():
    pipe = _build_synthetic_pipeline()
    with pytest.raises(ValueError):
        predict_message("   ", pipeline=pipe)
    with pytest.raises(ValueError):
        predict_message(123, pipeline=pipe)  # type: ignore[arg-type]


def test_predict_message_output_schema_and_probabilities():
    pipe = _build_synthetic_pipeline()
    res = predict_message(
        "URGENT: Verify your account password and OTP immediately at http://bit.ly/verify",
        pipeline=pipe,
    )
    expected_keys = {
        "predicted_class",
        "predicted_label",
        "is_suspicious",
        "phishing_probability",
        "legitimate_probability",
        "confidence",
        "char_count",
        "word_count",
        "indicators",
        "highlighted_html",
        "top_model_tokens",
        "explanation_summary",
    }
    assert expected_keys.issubset(res.keys())
    assert res["predicted_class"] == 1
    assert res["predicted_label"] == "PHISHING / SUSPICIOUS"
    assert res["is_suspicious"] is True
    assert 0.0 <= res["phishing_probability"] <= 1.0
    assert 0.0 <= res["legitimate_probability"] <= 1.0
    assert abs((res["phishing_probability"] + res["legitimate_probability"]) - 1.0) < 1e-3
    assert len(res["indicators"]) >= 1


def test_predict_message_legitimate_class():
    pipe = _build_synthetic_pipeline()
    res = predict_message(
        "Hi team, please review the project documentation and meeting agenda before Friday.",
        pipeline=pipe,
    )
    assert res["predicted_class"] == 0
    assert res["predicted_label"] == "LEGITIMATE"
    assert res["is_suspicious"] is False
    assert 0.0 <= res["legitimate_probability"] <= 1.0


def test_safe_html_escaping_blocks_xss_injection():
    malicious_input = '<script>alert("xss")</script> Urgent verify your password now!'
    indicators = detect_suspicious_indicators(malicious_input)
    safe_html = build_safe_highlighted_html(malicious_input, indicators)
    assert "<script>" not in safe_html
    assert "&lt;script&gt;" in safe_html


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="Trained model artifact not yet generated")
def test_saved_production_pipeline_end_to_end():
    pipe = load_trained_pipeline(MODEL_PATH)
    phishing_res = predict_message(
        "URGENT: Your bank account has been suspended. Click here to verify your password and OTP: http://bit.ly/bank-verify",
        pipeline=pipe,
    )
    legit_res = predict_message(
        "Hi team, attached is the meeting schedule for Thursday morning engineering sync. Best regards.",
        pipeline=pipe,
    )

    assert phishing_res["predicted_class"] == 1
    assert phishing_res["phishing_probability"] > 0.5
    assert legit_res["predicted_class"] == 0
    assert legit_res["legitimate_probability"] > 0.5
