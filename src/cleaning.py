"""Interactive data cleaning operations for CSV Clinic.

All operations operate on a *working copy* of the data. The original uploaded
dataset is never modified. A :class:`CleaningSession` tracks the working copy
and a history of applied operations so users can preview, review, and reset.
"""

from __future__ import annotations

from typing import Dict, List, Optional

import pandas as pd


class CleaningSession:
    """Holds a working copy of a dataset and tracks applied cleaning ops."""

    def __init__(self, df: pd.DataFrame):
        self.original: pd.DataFrame = df  # never modified
        self.working: pd.DataFrame = df.copy()
        self.history: List[dict] = []

    # ------------------------------------------------------------------ #
    # Lifecycle
    # ------------------------------------------------------------------ #
    def reset(self) -> None:
        """Reset the working copy to the original and clear history."""
        self.working = self.original.copy()
        self.history = []

    def snapshot(self) -> pd.DataFrame:

    # ------------------------------------------------------------------ #
    # Operation registry
    # ------------------------------------------------------------------ #
    def apply(self, operation: str, params: Optional[dict] = None) -> dict:
        """Apply a named cleaning operation to the working copy.

        Parameters
        ----------
        operation : str
            One of the supported operation names.
        params : dict, optional
            Operation-specific parameters.

        Returns
        -------
        dict
            Info about the operation: name, rows_before, rows_after,
            columns_before, columns_after, removed_count, message, success.
        """
        params = params or {}
        rows_before = len(self.working)
        cols_before = len(self.working.columns)

        handler = _OPERATIONS.get(operation)
        if handler is None:
            return {
                "operation": operation,
                "success": False,
                "message": f"Unknown operation: {operation}",
                "rows_before": rows_before,
                "rows_after": rows_before,
                "columns_before": cols_before,
                "columns_after": cols_before,
            }

        try:
            info = handler(self.working, **params)
        except Exception as exc:  # pragma: no cover - defensive
            return {
                "operation": operation,
                "success": False,
                "message": f"Operation failed: {exc}",
                "rows_before": rows_before,
                "rows_after": len(self.working),
                "columns_before": cols_before,
                "columns_after": len(self.working.columns),
            }

        # Normalize info keys
        info.setdefault("operation", operation)
        info.setdefault("success", True)
        info.setdefault("rows_before", rows_before)
        info.setdefault("rows_after", len(self.working))
        info.setdefault("columns_before", cols_before)
        info.setdefault("columns_after", len(self.working.columns))

        # Handlers return the (possibly new) dataframe under info["dataframe"];

    # ------------------------------------------------------------------ #
    # History
    # ------------------------------------------------------------------ #
    def applied_operations(self) -> List[dict]:
        """Return the list of applied operation info dicts."""
        return list(self.history)

    def operations_summary(self) -> List[str]:
        """Return human-readable descriptions of applied operations."""
        return [h.get("message", h.get("operation", "?")) for h in self.history]
        # reassign the working copy so the session tracks it.

# --------------------------------------------------------------------------- #
# Individual operation handlers
# Each receives (df, **params) and returns an info dict. The df is mutated in
# place; info["dataframe"] holds the same object so the session keeps working
# on it.
# --------------------------------------------------------------------------- #

def _remove_duplicates(df: pd.DataFrame, **params) -> dict:
    removed = int(df.duplicated(keep="first").sum())
    df = df.drop_duplicates(keep="first").reset_index(drop=True)
    return {
        "success": True,
        "message": f"Removed {removed} duplicate row(s).",
        "removed_count": removed,
        "dataframe": df,
    }
        self.working = info.get("dataframe", self.working)

        self.history.append(info)
        return info
        """Return a copy of the current working dataframe."""
        return self.working.copy()

def _drop_columns_missing(df: pd.DataFrame, threshold: float = 50.0, **params) -> dict:
    """Drop columns whose missing percentage exceeds ``threshold``."""
    missing_pct = df.isna().mean() * 100
    to_drop = list(missing_pct[missing_pct > threshold].index)
    dropped_names = list(to_drop)
    if to_drop:
        df = df.drop(columns=to_drop)
    return {
        "success": True,
        "message": (
            f"Dropped {len(dropped)} column(s) with >{threshold:.0f}% missing: "
            + ", ".join(dropped_names)
            if dropped_names
            else f"No columns had >{threshold:.0f}% missing values."
        ),
        "removed_count": len(dropped_names),
        "dropped_columns": dropped_names,
        "dataframe": df,
    }


def _remove_rows_missing(df: pd.DataFrame, **params) -> dict:
    """Drop any row containing at least one missing value."""
    before = len(df)
    df = df.dropna().reset_index(drop=True)
    removed = before - len(df)
    return {
        "success": True,
        "message": f"Removed {removed} row(s) containing missing value(s).",
        "removed_count": removed,
        "dataframe": df,
    }