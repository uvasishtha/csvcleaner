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