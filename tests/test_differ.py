"""Tests for the core diff engine."""

from __future__ import annotations

import pandas as pd
import pytest

from src.differ import compute_diffs, DiffRecord


def test_known_diff_detected(payroll_df: pd.DataFrame, wages_df: pd.DataFrame) -> None:
    """Alice Brown's Net Pay (1800 vs 1850) must appear as a VALUE diff."""
    diffs = compute_diffs(
        payroll_df,
        wages_df,
        name_col1="Employee Name",
        name_col2="Employee Name",
    )
    alice_net_diffs = [
        d for d in diffs
        if "Alice" in d.employee_name and d.column == "Net Pay" and d.diff_type == "VALUE"
    ]
    assert len(alice_net_diffs) == 1, (
        f"Expected exactly 1 VALUE diff for Alice Brown / Net Pay, got: {alice_net_diffs}"
    )
    record = alice_net_diffs[0]
    assert record.val_file1 == 1800.00
    assert record.val_file2 == 1850.00


def test_identical_rows_no_diff(payroll_df: pd.DataFrame, identical_df: pd.DataFrame) -> None:
    """Two DataFrames with matching values produce zero diffs."""
    diffs = compute_diffs(
        payroll_df,
        identical_df,
        name_col1="Employee Name",
        name_col2="Employee Name",
    )
    assert diffs == [], f"Expected no diffs, got: {diffs}"


def test_missing_employee_flagged() -> None:
    """An employee in file 1 but not file 2 is flagged as MISSING."""
    df1 = pd.DataFrame({
        "Employee Name": ["Mr John Smith", "Mrs Jane Doe"],
        "Net Pay": [2500.00, 3100.00],
    })
    df2 = pd.DataFrame({
        "Employee Name": ["John Smith"],
        "Net": [2500.00],
    })
    diffs = compute_diffs(df1, df2, name_col1="Employee Name", name_col2="Employee Name")
    missing = [d for d in diffs if d.diff_type == "MISSING"]
    assert len(missing) == 1
    assert "Doe" in missing[0].employee_name or "Jane" in missing[0].employee_name


def test_new_employee_flagged() -> None:
    """An employee in file 2 but not file 1 is flagged as NEW."""
    df1 = pd.DataFrame({
        "Employee Name": ["John Smith"],
        "Net Pay": [2500.00],
    })
    df2 = pd.DataFrame({
        "Employee Name": ["John Smith", "New Person"],
        "Net": [2500.00, 999.00],
    })
    diffs = compute_diffs(df1, df2, name_col1="Employee Name", name_col2="Employee Name")
    new = [d for d in diffs if d.diff_type == "NEW"]
    assert len(new) == 1
    assert "New" in new[0].employee_name or "Person" in new[0].employee_name
