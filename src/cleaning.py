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
        """Return a copy of the current working dataframe."""
        return self.working.copy()

    # ------------------------------------------------------------------ #
    # History
    # ------------------------------------------------------------------ #
    def applied_operations(self) -> List[dict]:
        """Return the list of applied operation info dicts."""
        return list(self.history)

    def operations_summary(self) -> List[str]:
        """Return human-readable descriptions of applied operations."""
        return [h.get("message", h.get("operation", "?")) for h in self.history]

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
        # reassign the working copy so the session tracks it.
        self.working = info.get("dataframe", self.working)

        self.history.append(info)
        return info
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


def _fill_numeric(df: pd.DataFrame, method: str = "mean", **params) -> dict:
    """Fill missing numeric values with mean or median."""
    filled_total = 0
    details = []
    for col in df.columns:
        numeric = pd.to_numeric(df[col], errors="coerce")
        if numeric.notna().mean() < 0.8:
            continue  # not a numeric column
        missing = numeric.isna()
        if not missing.any():
            continue
        if method == "mean":
            fill_value = float(numeric.mean())
        else:
            fill_value = float(numeric.median())
        if pd.isna(fill_value):
            continue
        df.loc[missing, col] = fill_value
        filled_total += int(missing.sum())
        details.append((col, fill_value))
    method_label = method.capitalize()
    return {
        "success": True,
        "message": (
            f"Filled {filled_total} missing numeric value(s) using {method_label}."
            if filled_total
            else f"No numeric missing values to fill with {method_label}."
        ),
        "removed_count": 0,
        "filled_count": filled_total,
        "columns_filled": [d[0] for d in details],
        "fill_values": {d[0]: d[1] for d in details},
        "dataframe": df,
    }


def _fill_categorical_mode(df: pd.DataFrame, **params) -> dict:
    """Fill missing categorical values with the mode."""
    filled_total = 0
    details = []
    for col in df.columns:
        numeric_ratio = pd.to_numeric(df[col], errors="coerce").notna().mean()
        if numeric_ratio >= 0.8:
            continue  # skip numeric columns
        series = df[col]
        missing = series.isna()
        if not missing.any():
            continue
        mode_vals = series.mode(dropna=True)
        if mode_vals.empty:
            continue
        fill_value = mode_vals.iloc[0]
        df.loc[missing, col] = fill_value
        filled_total += int(missing.sum())
        details.append((col, str(fill_value)))
    return {
        "success": True,
        "message": (
            f"Filled {filled_total} missing categorical value(s) using mode."
            if filled_total
            else "No categorical missing values to fill with mode."
        ),
        "removed_count": 0,
        "filled_count": filled_total,
        "columns_filled": [d[0] for d in details],
        "fill_values": {d[0]: d[1] for d in details},
        "dataframe": df,
    }


def _fill_custom(df: pd.DataFrame, value: str = "", **params) -> dict:
    """Fill all missing values with a custom (string) value."""
    if value is None:
        value = ""
    before_missing = int(df.isna().sum().sum())
    for col in df.columns:
        if df[col].isna().any():
            try:
                df[col] = df[col].fillna(value)
            except (TypeError, ValueError):
                df[col] = df[col].astype(object).fillna(value)
    after_missing = int(df.isna().sum().sum())
    filled = before_missing - after_missing
    return {
        "success": True,
        "message": f"Filled {filled} missing value(s) with '{value}'.",
        "removed_count": 0,
        "filled_count": filled,
        "fill_value": value,
        "dataframe": df,
    }


def _convert_column(df: pd.DataFrame, column: str, to_type: str, **params) -> dict:
    """Convert a single column to numeric or datetime, coercing failures to NaN."""
    series = df[column]
    failures = 0
    if to_type == "numeric":
        converted = pd.to_numeric(series, errors="coerce")
        failures = int(series.notna().sum() - converted.notna().sum())
        df[column] = converted
        label = "numeric"
    elif to_type == "datetime":
        try:
            converted = pd.to_datetime(series, errors="coerce")
        except Exception:
            converted = series
            failures = int(series.notna().sum())
        failures = int(series.notna().sum() - converted.notna().sum())
        df[column] = converted
        label = "datetime"
    else:
        return {
            "success": False,
            "message": f"Unsupported conversion type: {to_type}",
            "dataframe": df,
        }
    return {
        "success": True,
        "message": (
            f"Converted '{column}' to {label}."
            + (f" {failures} value(s) could not be converted and became missing."
                 if failures else "")
        ),
        "removed_count": 0,
        "conversion_failures": failures,
        "column": column,
        "to_type": to_type,
        "dataframe": df,
    }


def _convert_columns(df: pd.DataFrame, columns: Optional[List[str]] = None,
                     to_type: str = "numeric", **params) -> dict:
    """Convert multiple columns to a target type."""
    columns = columns or []
    total_failures = 0
    messages = []
    for col in columns:
        if col not in df.columns:
            messages.append(f"'{col}' not found.")
            continue
        result = _convert_column(df, col, to_type)
        total_failures += int(result.get("conversion_failures", 0))
        messages.append(result.get("message", ""))
    return {
        "success": True,
        "message": " ".join(messages),
        "removed_count": 0,
        "conversion_failures": total_failures,
        "columns_converted": columns,
        "to_type": to_type,
        "dataframe": df,
    }
# --------------------------------------------------------------------------- #
# Operation name -> handler mapping
# --------------------------------------------------------------------------- #

_OPERATIONS: Dict[str, callable] = {
    "remove_duplicates": _remove_duplicates,
    "drop_columns_missing": _drop_columns_missing,
    "remove_rows_missing": _remove_rows_missing,
    "fill_numeric_mean": lambda df, **p: _fill_numeric(df, method="mean", **p),
    "fill_numeric_median": lambda df, **p: _fill_numeric(df, method="median", **p),
    "fill_categorical_mode": _fill_categorical_mode,
    "fill_custom": _fill_custom,
    "convert_columns": _convert_columns,
}


def preview_impact(session: CleaningSession, operation: str,
                   params: Optional[dict] = None) -> dict:
    """Preview an operation without applying it.

    Returns an info dict describing what *would* happen, based on a temporary
    copy of the working dataframe.
    """
    params = params or {}
    temp = CleaningSession(session.working.copy())
    info = temp.apply(operation, params)
    return info