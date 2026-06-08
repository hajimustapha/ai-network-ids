"""
utils/data_loader.py
Safe CSV loading and feature validation helpers.
"""

import os
import pandas as pd
from typing import Optional


def load_csv_file(filepath: str) -> tuple[Optional[pd.DataFrame], Optional[str]]:
    """
    Load a CSV from disk with basic sanity checks.

    Returns (dataframe, None) on success or (None, error_message) on failure.
    """
    if not os.path.exists(filepath):
        return None, "Uploaded file not found on server."

    try:
        df = pd.read_csv(filepath)
    except Exception as exc:
        return None, f"Could not parse CSV: {exc}"

    if df.empty:
        return None, "The uploaded CSV file is empty."

    if len(df) > 50_000:
        return None, "File exceeds 50 000 rows. Please upload a smaller sample."

    return df, None


def validate_csv_features(df: pd.DataFrame, expected_features: list) -> list:
    """
    Compare uploaded CSV columns against expected feature list.

    Returns a list of warning strings (empty = all good).
    """
    warnings = []
    uploaded_cols = set(df.columns.tolist())
    expected_cols = set(expected_features)

    missing = expected_cols - uploaded_cols
    extra   = uploaded_cols - expected_cols - {"label", "class", "attack_type"}

    if missing:
        warnings.append(
            f"Missing {len(missing)} expected column(s): "
            + ", ".join(sorted(missing)[:10])
            + ("..." if len(missing) > 10 else "")
        )

    if extra:
        warnings.append(
            f"{len(extra)} unrecognised column(s) will be ignored: "
            + ", ".join(sorted(extra)[:10])
        )

    return warnings
