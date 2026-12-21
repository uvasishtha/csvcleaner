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