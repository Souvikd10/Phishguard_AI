"""Unit tests for text preprocessing, validation, and dataset cleaning."""

from __future__ import annotations

import pandas as pd
import pytest

from config import MAX_MESSAGE_LENGTH, MIN_MESSAGE_LENGTH
from preprocess import (
    clean_text,
    clean_text_series,
    load_and_clean_dataset,
    validate_message_input,
)


def test_clean_text_normalizes_html_whitespace_and_case():
    raw = "  <p>URGENT &amp; Verify</p>\n\tYour   Account!!  "
    cleaned = clean_text(raw)
    assert cleaned == "urgent & verify your account!!"


def test_clean_text_strips_control_characters():
    raw = "Hello\x00World\x07Test"
    assert clean_text(raw) == "hello world test"


def test_clean_text_rejects_non_string():
    with pytest.raises(TypeError):
        clean_text(12345)  # type: ignore[arg-type]


def test_clean_text_series_handles_mixed_values():
    result = clean_text_series(["  Hello ", None, "<b>WORLD</b>"])
    assert result == ["hello", "", "world"]


def test_validate_message_input_rejects_empty_and_whitespace():
    with pytest.raises(ValueError, match="non-empty"):
        validate_message_input("   \n\t  ")


def test_validate_message_input_rejects_non_string():
    with pytest.raises(ValueError, match="plain text"):
        validate_message_input(None)


def test_validate_message_input_rejects_too_short():
    short_msg = "a" * (MIN_MESSAGE_LENGTH - 1)
    with pytest.raises(ValueError, match="too short"):
        validate_message_input(short_msg)


def test_validate_message_input_rejects_too_long():
    too_long = "x" * (MAX_MESSAGE_LENGTH + 1)
    with pytest.raises(ValueError, match="safety limit"):
        validate_message_input(too_long)


def test_validate_message_input_accepts_valid_text():
    msg = "  Meeting tomorrow at 10 AM in room 302.  "
    assert validate_message_input(msg) == "Meeting tomorrow at 10 AM in room 302."


def test_load_and_clean_dataset_cleans_nulls_empty_and_duplicates(tmp_path):
    csv_path = tmp_path / "sample.csv"
    df = pd.DataFrame(
        {
            "Unnamed: 0": [0, 1, 2, 3, 4, 5],
            "Email Text": [
                "Urgent: verify your password now",
                "Urgent: verify your password now",  # duplicate
                None,  # null
                "empty",  # literal empty
                "   ",  # whitespace
                "Hey, see you at lunch tomorrow.",
            ],
            "Email Type": [
                "Phishing Email",
                "Phishing Email",
                "Safe Email",
                "Phishing Email",
                "Safe Email",
                "Safe Email",
            ],
        }
    )
    df.to_csv(csv_path, index=False)

    cleaned_df, stats = load_and_clean_dataset(csv_path)
    assert len(cleaned_df) == 2
    assert stats["raw_rows"] == 6
    assert stats["null_text_rows"] == 1
    assert stats["literal_empty_rows"] == 1
    assert stats["whitespace_only_rows"] == 1
    assert stats["duplicate_rows_removed"] == 1
    assert set(cleaned_df["label"].tolist()) == {0, 1}


def test_load_and_clean_dataset_raises_on_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_and_clean_dataset(tmp_path / "missing.csv")
