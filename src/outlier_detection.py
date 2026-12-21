"""Outlier detection using the interquartile range (IQR) method."""

from __future__ import annotations

from typing import Dict, List, Tuple

import pandas as pd


def detect_outliers(series: pd.Series) -> Dict[str, object]:
    """Detect potential outliers in a numeric series using the IQR method.

    Returns a dict with keys:
        column, q1, q3, iqr, lower_bound, upper_bound,
        outlier_count, outlier_pct, outlier_indices, outlier_values
    """
    numeric = pd.to_numeric(series, errors="coerce").dropna()
    col_name = getattr(series, "name", "column")

    result: Dict[str, object] = {
        "column": col_name,
        "q1": None,
        "q3": None,
        "iqr": None,
        "lower_bound": None,
        "upper_bound": None,
        "outlier_count": 0,
        "outlier_pct": 0.0,
        "outlier_indices": [],
        "outlier_values": [],
    }

    if len(numeric) == 0:
        return result

    q1 = float(numeric.quantile(0.25))
    q3 = float(numeric.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outlier_mask = (numeric < lower_bound) | (numeric > upper_bound)
    outlier_indices = list(numeric.index[outlier_mask])
    outlier_values = [float(v) for v in numeric[outlier_mask]]

    outlier_count = int(outlier_mask.sum())
    outlier_pct = (outlier_count / len(numeric) * 100) if len(numeric) else 0.0

    result.update(
        {
            "q1": round(q1, 4),
            "q3": round(q3, 4),
            "iqr": round(iqr, 4),
            "lower_bound": round(lower_bound, 4),
            "upper_bound": round(upper_bound, 4),
            "outlier_count": outlier_count,
            "outlier_pct": round(outlier_pct, 2),
            "outlier_indices": outlier_indices,
            "outlier_values": outlier_values,
        }
    )
    return result


def detect_outliers_dataframe(df: pd.DataFrame) -> List[Dict[str, object]]:
    """Detect outliers for every numeric column in the dataframe.

    Returns a list of per-column outlier result dicts.
    """
    results: List[Dict[str, object]] = []
    for col in df.columns:
        series = df[col]
        numeric = pd.to_numeric(series, errors="coerce")
        # Only treat as numeric if a reasonable share converts.
        if numeric.notna().mean() >= 0.5 and numeric.notna().any():
            results.append(detect_outliers(series))
    return results


def total_outlier_count(df: pd.DataFrame) -> int:
    """Return the total number of outlier cells across numeric columns."""
    return sum(int(r["outlier_count"]) for r in detect_outliers_dataframe(df))