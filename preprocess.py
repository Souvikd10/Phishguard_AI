"""Data loading, validation, and text preprocessing utilities for PhishGuard AI."""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Iterable

import pandas as pd

from config import (
    DATASET_PATH,
    LABEL_MAPPING,
    MAX_MESSAGE_LENGTH,
    MIN_MESSAGE_LENGTH,
    RAW_LABEL_COLUMN,
    RAW_TEXT_COLUMN,
)

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")
_WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str, max_raw_chars: int = 50000) -> str:
    """Normalize raw email or SMS text for TF-IDF vectorization.

    Performs HTML unescaping, strips HTML tags and control characters,
    lowercases text, and collapses repeated whitespace without mutating
    lexical security cues such as URLs or keywords. Caps extreme outlier
    payloads at `max_raw_chars` to guarantee bounded preprocessing latency.
    """
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    bounded = text[:max_raw_chars] if len(text) > max_raw_chars else text
    normalized = html.unescape(bounded)
    normalized = _HTML_TAG_RE.sub(" ", normalized)
    normalized = _CONTROL_CHAR_RE.sub(" ", normalized)
    normalized = normalized.lower()
    normalized = _WHITESPACE_RE.sub(" ", normalized).strip()
    return normalized


def clean_text_series(texts: Iterable[str]) -> list[str]:
    """Vectorization-ready batch wrapper for scikit-learn FunctionTransformer."""
    cleaned: list[str] = []
    for item in texts:
        if item is None:
            cleaned.append("")
        elif isinstance(item, str):
            cleaned.append(clean_text(item))
        else:
            cleaned.append(clean_text(str(item)))
    return cleaned


def validate_message_input(
    text: object,
    min_length: int = MIN_MESSAGE_LENGTH,
    max_length: int = MAX_MESSAGE_LENGTH,
) -> str:
    """Validate and normalize a user-submitted message prior to inference."""
    if not isinstance(text, str):
        raise ValueError("Message input must be plain text.")

    stripped = text.strip()
    if not stripped:
        raise ValueError("Please enter a non-empty email, SMS, or text message to analyze.")

    if len(stripped) < min_length:
        raise ValueError(
            f"Message is too short ({len(stripped)} characters). "
            f"Please provide at least {min_length} characters for reliable analysis."
        )

    if len(stripped) > max_length:
        raise ValueError(
            f"Message exceeds the {max_length:,}-character safety limit "
            f"({len(stripped):,} characters provided)."
        )

    cleaned = clean_text(stripped)
    if not cleaned:
        raise ValueError("Message contains no analyzable text after normalization.")

    return stripped


def load_and_clean_dataset(csv_path: Path = DATASET_PATH) -> tuple[pd.DataFrame, dict]:
    """Load Phishing_Email.csv, validate schema, clean text, and deduplicate.

    Returns:
        cleaned_df: DataFrame with columns ['text', 'cleaned_text', 'label', 'raw_label'].
        stats: Dictionary documenting raw counts, removed records, and final class balance.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Dataset not found at '{csv_path}'. "
            "Run `python train_model.py --download` or follow instructions in data/README.md."
        )

    df = pd.read_csv(csv_path)
    missing_cols = [c for c in (RAW_TEXT_COLUMN, RAW_LABEL_COLUMN) if c not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Dataset at '{csv_path}' is missing required columns: {missing_cols}. "
            f"Found columns: {list(df.columns)}"
        )

    raw_rows = int(len(df))
    raw_label_counts = {
        str(k): int(v) for k, v in df[RAW_LABEL_COLUMN].value_counts(dropna=False).to_dict().items()
    }
    null_text_rows = int(df[RAW_TEXT_COLUMN].isna().sum())
    null_label_rows = int(df[RAW_LABEL_COLUMN].isna().sum())

    working = df[[RAW_TEXT_COLUMN, RAW_LABEL_COLUMN]].dropna(
        subset=[RAW_TEXT_COLUMN, RAW_LABEL_COLUMN]
    ).copy()

    working[RAW_TEXT_COLUMN] = working[RAW_TEXT_COLUMN].astype(str).str.strip()
    whitespace_only_rows = int((working[RAW_TEXT_COLUMN] == "").sum())
    literal_empty_rows = int((working[RAW_TEXT_COLUMN].str.lower() == "empty").sum())

    working = working[
        (working[RAW_TEXT_COLUMN] != "") & (working[RAW_TEXT_COLUMN].str.lower() != "empty")
    ].copy()

    working["cleaned_text"] = working[RAW_TEXT_COLUMN].map(clean_text)
    empty_after_cleaning_rows = int((working["cleaned_text"] == "").sum())
    working = working[working["cleaned_text"] != ""].copy()

    working["label"] = working[RAW_LABEL_COLUMN].map(LABEL_MAPPING)
    unknown_label_rows = int(working["label"].isna().sum())
    working = working.dropna(subset=["label"]).copy()
    working["label"] = working["label"].astype(int)

    # Remove conflicting-label texts before deduplication to prevent label noise/leakage
    label_nunique = working.groupby("cleaned_text")["label"].nunique()
    conflicting_texts = label_nunique[label_nunique > 1].index
    conflicting_rows_removed = int(working["cleaned_text"].isin(conflicting_texts).sum())
    if conflicting_rows_removed > 0:
        working = working[~working["cleaned_text"].isin(conflicting_texts)].copy()

    before_dedup = int(len(working))
    working = working.drop_duplicates(subset=["cleaned_text"], keep="first").reset_index(drop=True)
    duplicate_rows_removed = before_dedup - int(len(working))

    cleaned_df = working.rename(
        columns={
            RAW_TEXT_COLUMN: "text",
            RAW_LABEL_COLUMN: "raw_label",
        }
    )[["text", "cleaned_text", "label", "raw_label"]]

    final_label_counts = {
        str(k): int(v) for k, v in cleaned_df["raw_label"].value_counts().to_dict().items()
    }

    stats = {
        "raw_rows": raw_rows,
        "raw_label_counts": raw_label_counts,
        "null_text_rows": null_text_rows,
        "null_label_rows": null_label_rows,
        "whitespace_only_rows": whitespace_only_rows,
        "literal_empty_rows": literal_empty_rows,
        "empty_after_cleaning_rows": empty_after_cleaning_rows,
        "unknown_label_rows": unknown_label_rows,
        "conflicting_rows_removed": conflicting_rows_removed,
        "duplicate_rows_removed": duplicate_rows_removed,
        "cleaned_rows": int(len(cleaned_df)),
        "final_label_counts": final_label_counts,
        "legitimate_count": int((cleaned_df["label"] == 0).sum()),
        "phishing_count": int((cleaned_df["label"] == 1).sum()),
        "avg_char_length": round(float(cleaned_df["cleaned_text"].str.len().mean()), 1),
        "median_word_count": int(cleaned_df["cleaned_text"].str.split().str.len().median()),
    }

    return cleaned_df, stats
