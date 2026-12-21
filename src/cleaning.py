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