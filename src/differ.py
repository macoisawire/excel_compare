"""Core diff engine for payroll comparison."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import pandas as pd

from src.matcher import COLUMN_MAP, detect_name_column, match_employees, strip_title

_NUMERIC_THRESHOLD = 0.01


@dataclass
class DiffRecord:
    employee_name: str
    column: str  # payroll_summary column name (left side of COLUMN_MAP)
    val_file1: Any
    val_file2: Any
    diff_type: Literal["VALUE", "TYPE", "MISSING", "NEW"]


def _normalise(value: Any) -> Any:
    """Strip strings, treat empty/None as None, round floats to 2dp."""
    if value is None:
        return None
    if isinstance(value, str):
        v = value.strip()
        return None if v == "" else v
    if isinstance(value, float):
        return round(value, 2)
    return value


def _values_differ(a: Any, b: Any) -> bool:
    """Return True if normalised values are meaningfully different."""
    if a is None and b is None:
        return False
    if a is None or b is None:
        return True
    # Both numeric — apply threshold
    try:
        fa, fb = float(a), float(b)
        return abs(fa - fb) > _NUMERIC_THRESHOLD
    except (TypeError, ValueError):
        pass
    return a != b


def compute_diffs(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    name_col1: str | None = None,
    name_col2: str | None = None,
) -> list[DiffRecord]:
    """
    Compare two DataFrames and return a list of DiffRecords.

    name_col1/name_col2 override auto-detection when provided.
    Only columns present in COLUMN_MAP are compared.
    """
    if name_col1 is None:
        name_col1 = detect_name_column(df1)
    if name_col2 is None:
        name_col2 = detect_name_column(df2)

    matched_pairs, missing_rows, new_rows = match_employees(
        df1, df2, name_col1, name_col2
    )

    diffs: list[DiffRecord] = []

    # MISSING rows (in file 1, not in file 2)
    for row in missing_rows:
        name = strip_title(str(row[name_col1]))
        diffs.append(
            DiffRecord(
                employee_name=name,
                column="—",
                val_file1=row[name_col1],
                val_file2=None,
                diff_type="MISSING",
            )
        )

    # NEW rows (in file 2, not in file 1)
    for row in new_rows:
        name = strip_title(str(row[name_col2]))
        diffs.append(
            DiffRecord(
                employee_name=name,
                column="—",
                val_file1=None,
                val_file2=row[name_col2],
                diff_type="NEW",
            )
        )

    # Compare matched pairs column by column
    for row1, row2 in matched_pairs:
        employee_name = strip_title(str(row1[name_col1]))

        for col1, col2 in COLUMN_MAP.items():
            # Skip if column absent in either DataFrame
            if col1 not in df1.columns or col2 not in df2.columns:
                continue

            raw1 = row1.get(col1)
            raw2 = row2.get(col2)
            v1 = _normalise(raw1)
            v2 = _normalise(raw2)

            if not _values_differ(v1, v2):
                continue

            # Determine diff type
            if v1 is None or v2 is None:
                diff_type: Literal["VALUE", "TYPE", "MISSING", "NEW"] = "VALUE"
            elif type(v1) != type(v2):
                # Try numeric coercion — if both parse as numbers, treat as VALUE
                try:
                    float(v1)
                    float(v2)
                    diff_type = "VALUE"
                except (TypeError, ValueError):
                    diff_type = "TYPE"
            else:
                diff_type = "VALUE"

            diffs.append(
                DiffRecord(
                    employee_name=employee_name,
                    column=col1,
                    val_file1=v1,
                    val_file2=v2,
                    diff_type=diff_type,
                )
            )

    return diffs
