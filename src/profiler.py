"""Dataset profiling and overview statistics for CSV Clinic."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


def overview_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute high-level dataset overview metrics.

    Parameters
    ----------
    df : pandas.DataFrame
        The dataset to profile.

    Returns
    -------
    dict
        Dictionary with keys: total_rows, total_columns, total_missing,
        duplicate_rows, complete_rows, memory_usage.
    """
    total_rows = int(len(df))
    total_columns = int(len(df.columns))

    # Missing values: count NaN cells. Since data_loader already converts
    # known missing strings to NaN, we count nulls directly.
    total_missing = int(df.isna().sum().sum())


def format_memory(bytes_value: int) -> str:
    """Format a byte count into a human-readable string."""
    if bytes_value >= 1024 ** 3:
        return f"{bytes_value / 1024 ** 3:.2f} GB"
    if bytes_value >= 1024 ** 2:
        return f"{bytes_value / 1024 ** 2:.2f} MB"
    if bytes_value >= 1024:
        return f"{bytes_value / 1024:.2f} KB"
    return f"{bytes_value} bytes"


def column_statistics(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Compute per-column statistics for the overview table.

    For each column reports: name, detected type, non-null count, null count,
    null percentage, unique count, and (for numeric) mean/min/max.
    """
    stats: List[Dict[str, Any]] = []
    for col in df.columns:
        series = df[col]
        non_null = int(series.notna().sum())
        null_count = int(series.isna().sum())
        null_pct = (null_count / len(series) * 100) if len(series) else 0.0
        unique_count = int(series.nunique(dropna=True))

        col_type = _detect_series_type(series)

        entry: Dict[str, Any] = {
            "column": col,
            "type": col_type,
            "non_null": non_null,
            "null_count": null_count,
            "null_pct": round(null_pct, 2),
            "unique": unique_count,
        }

        if col_type == "Numeric":
            numeric = pd.to_numeric(series, errors="coerce")
            if numeric.notna().any():
                entry["mean"] = round(float(numeric.mean()), 4)
                entry["min"] = round(float(numeric.min()), 4)
                entry["max"] = round(float(numeric.max()), 4)

        stats.append(entry)
    return stats


def _detect_series_type(series: pd.Series) -> str:
    """Detect the dominant type of a single column series."""
    non_null = series.dropna()
    if len(non_null) == 0:
        return "Empty"

    # Try numeric conversion
    numeric = pd.to_numeric(non_null, errors="coerce")
    numeric_ratio = float(numeric.notna().mean())
    if numeric_ratio >= 0.8:
        return "Numeric"

    # Try datetime conversion
    try:
        parsed = pd.to_datetime(non_null, errors="coerce")
        datetime_ratio = float(parsed.notna().mean())
        if datetime_ratio >= 0.8:
            return "Datetime"
    except Exception:  # pragma: no cover - defensive
        pass

    return "Categorical"


def preview_rows(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return the first ``n`` rows of the dataframe for previewing."""
    return df.head(n)

    duplicate_rows = int(df.duplicated(keep=False).sum())
    complete_rows = int(df.dropna().shape[0])

    try:
        memory_usage = int(df.memory_usage(deep=True).sum())
    except Exception:
        memory_usage = 0

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "total_missing": total_missing,
        "duplicate_rows": duplicate_rows,
        "complete_rows": complete_rows,
        "memory_usage": memory_usage,
    }