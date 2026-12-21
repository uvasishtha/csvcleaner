"""Duplicate row detection for CSV Clinic."""

from __future__ import annotations

from typing import Dict, Tuple

import pandas as pd


def duplicate_summary(df: pd.DataFrame) -> Dict[str, object]:
    """Summarize duplicate rows in the dataframe.

    Returns a dict with keys:
        duplicate_rows, duplicate_pct, unique_rows, will_remove
    """
    total_rows = int(len(df))
    duplicate_mask = df.duplicated(keep=False)
    duplicate_rows = int(duplicate_mask.sum())
    duplicate_pct = (duplicate_rows / total_rows * 100) if total_rows else 0.0
    unique_rows = total_rows - duplicate_rows

    # Number of extra copies that would be removed by drop_duplicates.
    will_remove = int(df.duplicated(keep="first").sum())

    return {
        "duplicate_rows": duplicate_rows,
        "duplicate_pct": round(duplicate_pct, 2),
        "unique_rows": unique_rows,
        "will_remove": will_remove,
    }


def get_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Return all rows that are duplicated (including all copies)."""
    return df[df.duplicated(keep=False)]


def remove_duplicates(df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
    """Remove fully duplicated rows.

    Returns a tuple of (cleaned_df, removed_count).
    """
    removed_count = int(df.duplicated(keep="first").sum())
    cleaned = df.drop_duplicates(keep="first").reset_index(drop=True)
    return cleaned, removed_count