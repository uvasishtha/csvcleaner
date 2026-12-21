"""Tests for the outlier detection module."""

import pandas as pd

from src.outlier_detection import (
    detect_outliers,
    detect_outliers_dataframe,
    total_outlier_count,
)


def test_detect_outliers_iqr():
    # Values 1..10 are normal; 100 is an outlier.
    s = pd.Series([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 100], name="v")
    r = detect_outliers(s)
    assert r["outlier_count"] >= 1
    assert r["lower_bound"] is not None
    assert r["upper_bound"] is not None
    assert r["iqr"] > 0


def test_detect_outliers_no_outliers():
    s = pd.Series([5, 5, 5, 5, 5], name="v")
    r = detect_outliers(s)
    assert r["outlier_count"] == 0


def test_detect_outliers_empty():
    s = pd.Series([], dtype=float, name="v")
    r = detect_outliers(s)
    assert r["outlier_count"] == 0


def test_detect_outliers_dataframe():
    df = pd.DataFrame({"a": [1, 2, 3, 100], "b": ["x", "y", "z", "w"]})
    results = detect_outliers_dataframe(df)
    cols = {r["column"] for r in results}
    assert cols == {"a"}
    assert results[0]["outlier_count"] >= 1


def test_total_outlier_count():
    df = pd.DataFrame({"a": [1, 2, 3, 100], "b": [5, 5, 5, 5]})
    assert total_outlier_count(df) >= 1