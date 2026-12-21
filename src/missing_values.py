"""Missing-value analysis for CSV Clinic."""

from __future__ import annotations

from typing import Dict, List, Tuple

import pandas as pd


def missing_by_column(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate missing values for every column.

    Returns a DataFrame with columns:
        column, missing_count, missing_pct
    sorted by missing_pct descending.
    """
    records: List[dict] = []
    for col in df.columns:
        series = df[col]
        missing_count = int(series.isna().sum())
        missing_pct = (missing_count / len(series) * 100) if len(series) else 0.0
        records.append(
            {
                "column": col,
                "missing_count": missing_count,
                "missing_pct": round(missing_pct, 2),
            }
        )

    result = pd.DataFrame(records)
    if not result.empty:
        result = result.sort_values("missing_pct", ascending=False).reset_index(drop=True)
    return result


def total_missing(df: pd.DataFrame) -> int:
    """Return the total number of missing cells in the dataframe."""
    return int(df.isna().sum().sum())


def columns_with_high_missingness(df: pd.DataFrame, threshold: float = 50.0) -> List[str]:
    """Identify columns whose missing percentage exceeds ``threshold``."""
    mv = missing_by_column(df)
    high = mv[mv["missing_pct"] > threshold]
    return list(high["column"])


def missing_summary(df: pd.DataFrame) -> Dict[str, object]:
    """Return a compact missing-value summary dictionary."""
    mv = missing_by_column(df)
    total_cells = int(df.shape[0] * df.shape[1])
    total_missing_cells = int(mv["missing_count"].sum()) if not mv.empty else 0
    overall_pct = (total_missing_cells / total_cells * 100) if total_cells else 0.0
    return {
        "total_missing": total_missing_cells,
        "total_cells": total_cells,
        "overall_missing_pct": round(overall_pct, 2),
        "columns_with_missing": int((mv["missing_count"] > 0).sum()) if not mv.empty else 0,
        "high_missing_columns": columns_with_high_missingness(df),
    }