"""Fuzzy employee name matching and column mapping."""

from __future__ import annotations

import re

import pandas as pd
from rapidfuzz import process, fuzz

COLUMN_MAP: dict[str, str] = {
    "Net Pay": "Net",
    "Income Tax (-)": "Tax",
    "Employee NIC (-)": "EE NI",
    "Employee Pension": "WPR Pen (EE)",
    "Employer Pension": "ER Pension",
    "Employer NIC": "ER NI",
    "Leave Pay": "Hol Pay",
}

TITLE_PREFIXES = re.compile(
    r"^(Mr\.?|Mrs\.?|Miss|Ms\.?|Dr\.?|Prof\.?)\s+", re.IGNORECASE
)

MATCH_THRESHOLD = 90


def strip_title(name: str) -> str:
    """Remove common title prefixes from a name string."""
    if not isinstance(name, str):
        return str(name) if name is not None else ""
    return TITLE_PREFIXES.sub("", name.strip()).strip()


def detect_name_column(df: pd.DataFrame) -> str:
    """
    Return the column name most likely to contain employee names.
    Looks for a column where ≥ 70% of non-null values are strings
    containing at least one space.
    """
    best_col: str | None = None
    best_score = 0.0

    for col in df.columns:
        series = df[col].dropna()
        if series.empty:
            continue
        str_with_space = series.apply(
            lambda v: isinstance(v, str) and " " in v.strip()
        )
        score = str_with_space.sum() / len(series)
        if score > best_score:
            best_score = score
            best_col = col

    if best_col is None or best_score < 0.70:
        raise ValueError(
            "Could not auto-detect name column (no column has ≥70% 'Firstname Lastname' values). "
            "Please select the name column manually."
        )
    return best_col


def match_employees(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    name_col1: str,
    name_col2: str,
) -> tuple[list[tuple[pd.Series, pd.Series]], list[pd.Series], list[pd.Series]]:
    """
    Match employees between two DataFrames by fuzzy name comparison.

    Returns:
        matched_pairs: list of (row_from_df1, row_from_df2)
        missing: rows in df1 with no match in df2
        new: rows in df2 with no match in df1
    """
    # Build stripped-name lookup for df2
    df2_names: list[str] = [strip_title(str(v)) for v in df2[name_col2]]
    df2_available = list(range(len(df2)))  # indices still available for matching

    matched_pairs: list[tuple[pd.Series, pd.Series]] = []
    missing: list[pd.Series] = []

    for _, row1 in df1.iterrows():
        name1 = strip_title(str(row1[name_col1]))
        if not name1:
            missing.append(row1)
            continue

        # Only search among still-available df2 rows
        available_names = [df2_names[i] for i in df2_available]
        if not available_names:
            missing.append(row1)
            continue

        result = process.extractOne(
            name1,
            available_names,
            scorer=fuzz.token_sort_ratio,
            score_cutoff=MATCH_THRESHOLD,
        )
        if result is None:
            missing.append(row1)
        else:
            _, _score, idx_in_available = result
            df2_idx = df2_available[idx_in_available]
            matched_pairs.append((row1, df2.iloc[df2_idx]))
            df2_available.remove(df2_idx)

    new: list[pd.Series] = [df2.iloc[i] for i in df2_available]

    return matched_pairs, missing, new
