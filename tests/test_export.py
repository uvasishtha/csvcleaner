"""Tests for the export module."""

import json

import pandas as pd

from src.export import (
    dataframe_to_csv_bytes,
    build_report,
    report_to_json,
    report_to_csv_rows,
)


def test_dataframe_to_csv_bytes():
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    data = dataframe_to_csv_bytes(df)
    assert b"a,b" in data
    assert b"1,x" in data


def test_build_report_structure():
    orig = pd.DataFrame({"a": [1, None], "b": ["x", "y"]})
    clean = pd.DataFrame({"a": [1], "b": ["x"]})
    report = build_report(
        original_df=orig,
        cleaned_df=clean,
        missing_stats={"total_missing": 1},
        duplicate_stats={"duplicate_rows": 0},
        outlier_stats={"total_outlier_count": 0, "columns": []},
        type_stats={"columns": []},
        cleaning_history=[],
        filename="data.csv",
    )
    assert report["original_dataset"]["rows"] == 2
    assert report["final_dataset"]["rows"] == 1
    assert report["source_file"] == "data.csv"
    assert "generated_at" in report


def test_report_to_json():
    report = {"key": "value", "n": 1}
    s = report_to_json(report)
    parsed = json.loads(s)
    assert parsed["key"] == "value"


def test_report_to_csv_rows():
    report = {
        "source_file": "data.csv",
        "generated_at": "2024-01-01",
        "original_dataset": {"rows": 10, "columns": 3},
        "final_dataset": {"rows": 8, "columns": 3},
        "missing_values": {"total_missing": 5, "overall_missing_pct": 10.0, "columns_with_missing": 2},
        "duplicates": {"duplicate_rows": 2, "duplicate_pct": 20.0},
        "outliers": {"total_outlier_count": 1},
        "cleaning_operations_applied": [{"operation": "remove_duplicates", "message": "Removed 1 row"}],
    }
    rows = report_to_csv_rows(report)
    assert rows[0] == ["metric", "value"]
    assert any(r[0] == "original_rows" and r[1] == 10 for r in rows)