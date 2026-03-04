"""Load and normalise Excel sheets into DataFrames."""

from __future__ import annotations

import io
from typing import Any

import openpyxl
import pandas as pd
from openpyxl.utils.exceptions import InvalidFileException

_SKIP_KEYWORDS = {"total", "payroll", "summary", "report", "date", "period", "wages"}


def _find_header_row(ws: Any) -> int:
    """Return 0-based row index of the first real data/header row."""
    for i, row in enumerate(ws.iter_rows(max_row=20, values_only=True)):
        a, b = (row[0] if len(row) > 0 else None), (row[1] if len(row) > 1 else None)
        for cell in (a, b):
            if cell is None:
                continue
            if isinstance(cell, (int, float)):
                return i
            if isinstance(cell, str):
                val = cell.strip().lower()
                if val and val not in _SKIP_KEYWORDS:
                    return i
    raise ValueError("No data rows detected in sheet")


def load_workbook_sheets(file_bytes: bytes) -> dict[str, pd.DataFrame]:
    """Return a dict of {sheet_name: DataFrame} for every sheet in the workbook."""
    buf = io.BytesIO(file_bytes)
    try:
        wb = openpyxl.load_workbook(buf, read_only=False, data_only=True)
    except InvalidFileException as exc:
        raise ValueError(f"Cannot read file: {exc}") from exc

    result: dict[str, pd.DataFrame] = {}
    for name in wb.sheetnames:
        try:
            result[name] = _load_sheet_from_workbook(file_bytes, name)
        except ValueError:
            # Sheet has no data rows — include as empty so UI can still show it
            result[name] = pd.DataFrame()
    return result


def load_sheet(file_bytes: bytes, sheet_name: str) -> pd.DataFrame:
    """Load a single named sheet, auto-detecting and skipping header rows."""
    return _load_sheet_from_workbook(file_bytes, sheet_name)


def _load_sheet_from_workbook(file_bytes: bytes, sheet_name: str) -> pd.DataFrame:
    buf = io.BytesIO(file_bytes)
    try:
        wb = openpyxl.load_workbook(buf, read_only=False, data_only=True)
    except InvalidFileException as exc:
        raise ValueError(f"Cannot read file: {exc}") from exc

    if sheet_name not in wb.sheetnames:
        raise ValueError(f"Sheet '{sheet_name}' not found")

    ws = wb[sheet_name]

    # Check sheet has any content
    if ws.max_row is None or ws.max_row == 0:
        raise ValueError("No data rows detected in sheet")

    header_row_idx = _find_header_row(ws)

    buf2 = io.BytesIO(file_bytes)
    df = pd.read_excel(
        buf2,
        sheet_name=sheet_name,
        header=header_row_idx,
        engine="openpyxl",
    )

    # Drop fully-empty rows and columns
    df = df.dropna(how="all").reset_index(drop=True)
    df = df.loc[:, df.columns.notna()]
    df.columns = [str(c).strip() for c in df.columns]

    if df.empty:
        raise ValueError("No data rows detected in sheet")

    return df
