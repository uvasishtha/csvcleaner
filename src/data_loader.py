"""Data loading utilities for CSV Clinic.

Responsible for reading uploaded CSV bytes into a pandas DataFrame while
treating common missing-value strings as NaN. The original uploaded data is
never modified; callers work on a copy.
"""

from __future__ import annotations

import io
import logging
from typing import List, Tuple

import pandas as pd

logger = logging.getLogger("csvclinic")

# String tokens that should be interpreted as missing values.
MISSING_STRINGS: List[str] = [
    "", "NA", "N/A", "null", "None", "nan", "NaN", "-", "NULL",
    "n/a", "N/a", "NAN", "Na", "n", "NAN", "NAN ",
]


def load_csv(file_content: bytes, filename: str) -> Tuple[pd.DataFrame, dict]:
    """Load a CSV file from raw bytes.

    All columns are read as strings so that type inference and mixed-type
    detection can be performed downstream. Common missing-value strings are
    converted to NaN at load time.

    Parameters
    ----------
    file_content : bytes
        Raw contents of the uploaded CSV file.
    filename : str
        Original name of the uploaded file.

    Returns
    -------
    (df, metadata) : tuple[pandas.DataFrame, dict]
        The loaded DataFrame and a metadata dictionary.

    Raises
    ------
    ValueError
        If the file is empty, cannot be decoded, or cannot be parsed.
    """
    metadata: dict = {
        "filename": filename,
        "errors": [],
        "warnings": [],
        "columns": [],
        "row_count": 0,
        "column_count": 0,
        "memory_usage": 0,
    }

    if not file_content:
        raise ValueError("The uploaded file is empty.")

    # Decode bytes to text, trying UTF-8 first then latin-1 as a fallback.
    try:
        text = file_content.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = file_content.decode("latin-1")
            metadata["warnings"].append(
                "File was not valid UTF-8; decoded using latin-1."


def _make_unique(columns: List[str]) -> List[str]:
    """Ensure column names are unique by appending suffixes to duplicates."""
    seen: dict = {}
    unique: List[str] = []
    for col in columns:
        if col in seen:
            seen[col] += 1
            unique.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            unique.append(col)
    return unique


def infer_file_type(filename: str) -> str:
    """Return a human-readable description based on the file extension."""
    if filename.lower().endswith(".csv"):
        return "CSV"
    return "Text"
            )
        except Exception as exc:  # pragma: no cover - defensive
            raise ValueError(f"Unable to decode file contents: {exc}") from exc

    if not text or not text.strip():
        raise ValueError("The uploaded file is empty.")

    data = io.StringIO(text)

    try:
        # dtype=str keeps everything as-is for type detection downstream.
        # keep_default_na=False + na_values lets us control missing tokens.
        df = pd.read_csv(
            data,
            dtype=str,
            keep_default_na=False,
            na_values=MISSING_STRINGS,
        )
    except pd.errors.EmptyDataError as exc:
        raise ValueError("The CSV file contains no data.") from exc
    except Exception as exc:
        raise ValueError(f"Failed to parse CSV file: {exc}") from exc

    if df is None or df.empty:
        raise ValueError("The CSV file contains no data rows.")

    if df.columns is None or len(df.columns) == 0:
        raise ValueError("The CSV file has no columns.")

    # Normalize column names: strip whitespace and enforce uniqueness.
    original_columns = [str(c) for c in df.columns]
    cleaned = [c.strip() for c in original_columns]
    unique_columns = _make_unique(cleaned)
    df.columns = unique_columns

    metadata["filename"] = filename
    metadata["columns"] = unique_columns
    metadata["row_count"] = int(len(df))
    metadata["column_count"] = int(len(unique_columns))
    metadata["memory_usage"] = int(df.memory_usage(deep=True).sum())
    metadata["original_columns"] = original_columns

    return df, metadata