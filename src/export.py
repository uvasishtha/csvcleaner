"""Export functionality for CSV Clinic.

Generates downloadable CSV and JSON payloads for the cleaned dataset and the
data quality report. Nothing is written to disk; callers receive bytes/strings
to offer via Streamlit download buttons.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

import pandas as pd


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert a dataframe to UTF-8 CSV bytes (no index)."""
    return df.to_csv(index=False).encode("utf-8")


def build_report(original_df: pd.DataFrame, cleaned_df: pd.DataFrame,
                 missing_stats: Dict[str, Any],
                 duplicate_stats: Dict[str, Any],
                 outlier_stats: Dict[str, Any],
                 type_stats: Dict[str, Any],
                 cleaning_history: list,
                 filename: str) -> Dict[str, Any]:
    """Build a comprehensive data quality report dictionary."""
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "source_file": filename,
        "original_dataset": {
            "rows": int(len(original_df)),
            "columns": int(len(original_df.columns)),
            "column_names": list(original_df.columns),
        },
        "final_dataset": {
            "rows": int(len(cleaned_df)),
            "columns": int(len(cleaned_df.columns)),
            "column_names": list(cleaned_df.columns),
        },
        "missing_values": missing_stats,
        "duplicates": duplicate_stats,
        "outliers": outlier_stats,
        "data_types": type_stats,
        "cleaning_operations_applied": cleaning_history,
    }
    return report


def report_to_json(report: Dict[str, Any]) -> str:
    """Serialize the report dictionary to a JSON string."""
    import json

    return json.dumps(report, indent=2, default=str)


def report_to_csv_rows(report: Dict[str, Any]) -> list:
    """Flatten the report into a list of rows suitable for CSV export."""
    rows = []
    orig = report["original_dataset"]
    final = report["final_dataset"]
    rows.append(["metric", "value"])
    rows.append(["source_file", report.get("source_file", "")])
    rows.append(["generated_at", report.get("generated_at", "")])
    rows.append(["original_rows", orig["rows"]])
    rows.append(["original_columns", orig["columns"]])
    rows.append(["final_rows", final["rows"]])
    rows.append(["final_columns", final["columns"]])
    rows.append(["rows_removed", orig["rows"] - final["rows"]])
    rows.append(["columns_removed", orig["columns"] - final["columns"]])

    mv = report.get("missing_values", {})
    rows.append(["total_missing_cells", mv.get("total_missing", 0)])
    rows.append(["overall_missing_pct", mv.get("overall_missing_pct", 0)])
    rows.append(["columns_with_missing", mv.get("columns_with_missing", 0)])

    dup = report.get("duplicates", {})
    rows.append(["duplicate_rows", dup.get("duplicate_rows", 0)])
    rows.append(["duplicate_pct", dup.get("duplicate_pct", 0)])

    ot = report.get("outliers", {})
    rows.append(["total_outliers", ot.get("total_outlier_count", 0)])

    rows.append(["cleaning_operations", len(report.get("cleaning_operations_applied", []))])
    for op in report.get("cleaning_operations_applied", []):
        rows.append([f"op: {op.get('operation', '')}", op.get("message", "")])
    return rows