"""Programmatic test fixtures — no binary .xlsx files committed."""

from __future__ import annotations

import pytest
import pandas as pd


@pytest.fixture
def payroll_df() -> pd.DataFrame:
    """
    Simulates a Payroll Summary sheet (File 1).
    Employee names include titles; uses left-side COLUMN_MAP keys.
    Employee 3 has a deliberate Net Pay difference vs wages_df.
    """
    return pd.DataFrame(
        {
            "Employee Name": ["Mr John Smith", "Mrs Jane Doe", "Dr Alice Brown"],
            "Net Pay": [2500.00, 3100.00, 1800.00],       # Alice differs in wages_df
            "Income Tax (-)": [400.00, 620.00, 250.00],
            "Employee NIC (-)": [150.00, 210.00, 90.00],
            "Employee Pension": [125.00, 155.00, 90.00],
            "Employer Pension": [125.00, 155.00, 90.00],
            "Employer NIC": [200.00, 280.00, 110.00],
            "Leave Pay": [0.00, 0.00, 0.00],
        }
    )


@pytest.fixture
def wages_df() -> pd.DataFrame:
    """
    Simulates a Wages Summary sheet (File 2).
    No titles; uses right-side COLUMN_MAP values.
    Alice Brown has Net = 1850.00 (differs from payroll_df's 1800.00).
    """
    return pd.DataFrame(
        {
            "Employee Name": ["John Smith", "Jane Doe", "Alice Brown"],
            "Net": [2500.00, 3100.00, 1850.00],            # Alice differs
            "Tax": [400.00, 620.00, 250.00],
            "EE NI": [150.00, 210.00, 90.00],
            "WPR Pen (EE)": [125.00, 155.00, 90.00],
            "ER Pension": [125.00, 155.00, 90.00],
            "ER NI": [200.00, 280.00, 110.00],
            "Hol Pay": [0.00, 0.00, 0.00],
        }
    )


@pytest.fixture
def identical_df() -> pd.DataFrame:
    """Wages-format DataFrame identical to payroll_df values (no diffs expected)."""
    return pd.DataFrame(
        {
            "Employee Name": ["John Smith", "Jane Doe", "Alice Brown"],
            "Net": [2500.00, 3100.00, 1800.00],
            "Tax": [400.00, 620.00, 250.00],
            "EE NI": [150.00, 210.00, 90.00],
            "WPR Pen (EE)": [125.00, 155.00, 90.00],
            "ER Pension": [125.00, 155.00, 90.00],
            "ER NI": [200.00, 280.00, 110.00],
            "Hol Pay": [0.00, 0.00, 0.00],
        }
    )
