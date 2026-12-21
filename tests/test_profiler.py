"""Tests for the profiler module."""

import pandas as pd

from src.profiler import overview_metrics, format_memory, column_statistics


def test_overview_metrics_counts():
    df = pd.DataFrame(
        {
            "a": [1, 2, None, 4],
            "b": ["x", "x", "y", None],
        }
    )
    m = overview_metrics(df)
    assert m["total_rows"] == 4
    assert m["total_columns"] == 2
    assert m["total_missing"] == 2
    assert m["duplicate_rows"] == 0
    assert m["complete_rows"] == 2  # rows 0 and 2 are fully non-null? row0: 1,x complete; row1:2,x complete; wait row1 has a=2,b=x complete
    assert m["memory_usage"] >= 0


def test_overview_metrics_duplicates():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    m = overview_metrics(df)
    assert m["duplicate_rows"] == 2  # both copies of (1,x)
    assert m["complete_rows"] == 3


def test_format_memory():
    assert "KB" in format_memory(2048)
    assert "MB" in format_memory(2048 * 1024)
    assert "bytes" in format_memory(50)


def test_column_statistics_structure():
    df = pd.DataFrame({"num": [1.0, 2.0, 3.0], "cat": ["a", "b", "a"]})
    stats = column_statistics(df)
    assert len(stats) == 2
    by_col = {s["column"]: s for s in stats}
    assert by_col["num"]["type"] == "Numeric"
    assert by_col["cat"]["type"] == "Categorical"
    assert "mean" in by_col["num"]