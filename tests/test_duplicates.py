"""Tests for the duplicate detection module."""

import pandas as pd

from src.duplicate_detection import (
    duplicate_summary,
    get_duplicate_rows,
    remove_duplicates,
)


def test_duplicate_summary():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    s = duplicate_summary(df)
    assert s["duplicate_rows"] == 2
    assert s["will_remove"] == 1
    assert s["unique_rows"] == 1


def test_duplicate_summary_none():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    s = duplicate_summary(df)
    assert s["duplicate_rows"] == 0
    assert s["will_remove"] == 0


def test_get_duplicate_rows():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    dups = get_duplicate_rows(df)
    assert len(dups) == 2


def test_remove_duplicates_preserves_original():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    original = df.copy()
    cleaned, removed = remove_duplicates(df)
    assert removed == 1
    assert len(cleaned) == 2
    # original unchanged
    pd.testing.assert_frame_equal(df, original)