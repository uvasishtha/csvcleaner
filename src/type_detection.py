"""Data type detection and analysis for CSV Clinic."""

from __future__ import annotations

from typing import Dict, List, Tuple

import pandas as pd


def analyze_types(df: pd.DataFrame) -> List[Dict[str, object]]:
    """Analyze the detected type of every column.

    Returns a list of dicts with keys:
        column, detected_type, numeric_ratio, datetime_ratio,
        is_mixed, suggested_conversion, unique_count
    """
    results: List[Dict[str, object]] = []
    for col in df.columns:
        series = df[col]
        non_null = series.dropna()
        unique_count = int(non_null.nunique())

        if len(non_null) == 0:
            results.append(
                {
                    "column": col,
                    "detected_type": "Empty",
                    "numeric_ratio": 0.0,
                    "datetime_ratio": 0.0,
                    "is_mixed": False,
                    "suggested_conversion": None,
                    "unique_count": 0,
                }
            )
            continue

        numeric = pd.to_numeric(non_null, errors="coerce")
        numeric_ratio = float(numeric.notna().mean())

        try:
            parsed_dates = pd.to_datetime(non_null, errors="coerce")
            datetime_ratio = float(parsed_dates.notna().mean())
        except Exception:  # pragma: no cover - defensive
            datetime_ratio = 0.0

        # Determine dominant type and whether values are mixed.
        if numeric_ratio >= 0.8:
            detected_type = "Numeric"
            is_mixed = numeric_ratio < 1.0
        elif datetime_ratio >= 0.8:
            detected_type = "Datetime"
            is_mixed = datetime_ratio < 1.0
        else:
            detected_type = "Categorical"
            is_mixed = True  # strings are inherently "mixed" in the sense of no single coercion

        suggested_conversion = None
        if detected_type == "Categorical" and numeric_ratio >= 0.5:
            suggested_conversion = "numeric"
        elif detected_type == "Categorical" and datetime_ratio >= 0.5:
            suggested_conversion = "datetime"

        results.append(
            {
                "column": col,
                "detected_type": detected_type,
                "numeric_ratio": round(numeric_ratio, 2),
                "datetime_ratio": round(datetime_ratio, 2),
                "is_mixed": is_mixed,
                "suggested_conversion": suggested_conversion,
                "unique_count": unique_count,
            }
        )
    return results


def numeric_columns(df: pd.DataFrame) -> List[str]:
    """Return column names that are predominantly numeric."""
    numeric_cols: List[str] = []
    for col in df.columns:
        ratio = pd.to_numeric(df[col].dropna(), errors="coerce").notna().mean()
        if len(df[col].dropna()) and ratio >= 0.8:
            numeric_cols.append(col)
    return numeric_cols


def categorical_columns(df: pd.DataFrame) -> List[str]:
    """Return column names that are predominantly categorical."""
    cat_cols: List[str] = []
    for col in df.columns:
        non_null = df[col].dropna()
        if len(non_null) == 0:
            continue
        numeric_ratio = pd.to_numeric(non_null, errors="coerce").notna().mean()
        try:
            datetime_ratio = pd.to_datetime(non_null, errors="coerce").notna().mean()
        except Exception:
            datetime_ratio = 0.0
        if numeric_ratio < 0.8 and datetime_ratio < 0.8:
            cat_cols.append(col)
    return cat_cols


def datetime_columns(df: pd.DataFrame) -> List[str]:
    """Return column names that are predominantly datetime-like."""
    dt_cols: List[str] = []
    for col in df.columns:
        non_null = df[col].dropna()
        if len(non_null) == 0:
            continue
        try:
            ratio = pd.to_datetime(non_null, errors="coerce").notna().mean()
        except Exception:
            ratio = 0.0
        if ratio >= 0.8:
            dt_cols.append(col)
    return dt_cols