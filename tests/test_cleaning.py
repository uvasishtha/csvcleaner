"""Tests for the cleaning module."""

import pandas as pd

from src.cleaning import CleaningSession, preview_impact


def _make_df():
    return pd.DataFrame(
        {
            "a": [1, 2, None, 4, 4],
            "b": ["x", "x", "y", None, "x"],
            "c": [1.0, 2.0, 3.0, 4.0, 4.0],
        }
    )


def test_session_original_preserved():
    df = _make_df()
    original = df.copy()
    session = CleaningSession(df)
    session.apply("remove_duplicates")
    session.apply("remove_rows_missing")
    pd.testing.assert_frame_equal(session.original, original)


def test_remove_duplicates_op():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    session = CleaningSession(df)
    info = session.apply("remove_duplicates")
    assert info["success"]
    assert info["removed_count"] == 1
    assert len(session.working) == 2


def test_remove_rows_missing_op():
    session = CleaningSession(_make_df())
    info = session.apply("remove_rows_missing")
    assert info["success"]
    # rows with any missing: row2 (a=None), row3 (b=None) removed → 3 rows left
    assert len(session.working) == 3


def test_fill_numeric_mean_op():
    session = CleaningSession(_make_df())
    info = session.apply("fill_numeric_mean")
    assert info["success"]
    # column a had one None → filled with mean of [1,2,4] = 7/3
    assert pd.notna(session.working["a"]).all()
    assert session.working["a"].isna().sum() == 0


def test_fill_numeric_median_op():
    session = CleaningSession(_make_df())
    info = session.apply("fill_numeric_median")
    assert info["success"]
    assert pd.notna(session.working["a"]).all()


def test_fill_categorical_mode_op():
    session = CleaningSession(_make_df())
    info = session.apply("fill_categorical_mode")
    assert info["success"]
    assert session.working["b"].isna().sum() == 0


def test_fill_custom_op():
    session = CleaningSession(_make_df())
    info = session.apply("fill_custom", {"value": "MISSING"})
    assert info["success"]
    assert session.working.isna().sum().sum() == 0


def test_convert_numeric_op():
    df = pd.DataFrame({"num_str": ["1", "2", "bad", "4"], "keep": [1, 2, 3, 4]})
    session = CleaningSession(df)
    info = session.apply("convert_columns", {"columns": ["num_str"], "to_type": "numeric"})
    assert info["success"]
    assert info["conversion_failures"] == 1  # "bad" becomes NaN
    assert pd.api.types.is_numeric_dtype(session.working["num_str"])


def test_convert_datetime_op():
    df = pd.DataFrame({"date_str": ["2024-01-01", "not-a-date", "2024-01-03"]})
    session = CleaningSession(df)
    info = session.apply("convert_columns", {"columns": ["date_str"], "to_type": "datetime"})
    assert info["success"]
    assert info["conversion_failures"] == 1


def test_reset():
    session = CleaningSession(_make_df())
    session.apply("remove_rows_missing")
    assert len(session.working) < 5
    session.reset()
    assert len(session.working) == 5
    assert len(session.history) == 0


def test_preview_impact_does_not_mutate():
    session = CleaningSession(_make_df())
    before_len = len(session.working)
    preview_impact(session, "remove_rows_missing")
    assert len(session.working) == before_len
    assert len(session.history) == 0


def test_applied_operations_tracked():
    session = CleaningSession(_make_df())
    session.apply("fill_custom", {"value": "X"})
    hist = session.applied_operations()
    assert len(hist) == 1
    assert hist[0]["operation"] == "fill_custom"