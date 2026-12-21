"""Tests for the missing values module."""

import pandas as pd

from src.missing_values import (
    missing_by_column,
    total_missing,
    columns_with_high_missingness,
    missing_summary,
)


def test_missing_by_column():
    df = pd.DataFrame({"a": [1, None, 3], "b": [None, None, None], "c": [1, 2, 3]})
    mv = missing_by_column(df)
    by_col = {r.column: r for r in mv.itertuples(index=False)}
    assert by_col["a"].missing_count == 1
    assert by_col["b"].missing_count == 3
    assert by_col["c"].missing_count == 0
    # sorted by missing_pct descending
    assert mv.iloc[0].column == "b"


def test_total_missing():
    df = pd.DataFrame({"a": [1, None, 3], "b": [None, 2, None]})
    assert total_missing(df) == 3


def test_columns_with_high_missingness():
    df = pd.DataFrame({"a": [None, None, 1], "b": [1, 2, 3], "c": [None, 2, None]})
    high = columns_with_high_missingness(df, threshold=50.0)
    assert "a" in high  # 2/3 = 66%
    assert "b" not in high
    assert "c" in high  # 2/3 = 66%


def test_missing_summary():
    df = pd.DataFrame({"a": [1, None], "b": [None, None]})
    s = missing_summary(df)
    assert s["total_missing"] == 3
    assert s["columns_with_missing"] == 2
    assert s["overall_missing_pct"] == 75.0  # 3 missing of 4 cells