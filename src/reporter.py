"""Export diff results to a formatted .xlsx report in memory."""

from __future__ import annotations

import io
from datetime import datetime

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from src.differ import DiffRecord

_FILLS = {
    "VALUE": PatternFill("solid", fgColor="FFFF00"),   # yellow
    "TYPE": PatternFill("solid", fgColor="FFA500"),    # orange
    "MISSING": PatternFill("solid", fgColor="FF9999"), # light red
    "NEW": PatternFill("solid", fgColor="99FF99"),     # light green
}

_HEADER_FONT = Font(bold=True)


def _auto_fit_columns(ws: openpyxl.worksheet.worksheet.Worksheet) -> None:
    for col_cells in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_len + 4, 60)


def create_report(
    diffs: list[DiffRecord],
    filename1: str,
    filename2: str,
) -> io.BytesIO:
    """Return an in-memory .xlsx with Summary and Differences sheets."""
    wb = openpyxl.Workbook()

    # ── Sheet 1: Summary ──────────────────────────────────────────────────────
    ws_sum = wb.active
    ws_sum.title = "Summary"

    from collections import Counter
    type_counts = Counter(d.diff_type for d in diffs)

    summary_rows = [
        ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("File 1 (Payroll Summary)", filename1),
        ("File 2 (Wages Summary)", filename2),
        ("", ""),
        ("Diff Type", "Count"),
        ("VALUE", type_counts.get("VALUE", 0)),
        ("TYPE", type_counts.get("TYPE", 0)),
        ("MISSING", type_counts.get("MISSING", 0)),
        ("NEW", type_counts.get("NEW", 0)),
        ("TOTAL", len(diffs)),
    ]

    for row_data in summary_rows:
        ws_sum.append(list(row_data))

    # Bold the header rows
    for row_idx in (1, 2, 3, 5, 10):
        for cell in ws_sum[row_idx]:
            cell.font = _HEADER_FONT

    # Colour the diff-type count rows
    for row_idx, diff_type in ((6, "VALUE"), (7, "TYPE"), (8, "MISSING"), (9, "NEW")):
        fill = _FILLS[diff_type]
        for cell in ws_sum[row_idx]:
            cell.fill = fill

    _auto_fit_columns(ws_sum)

    # ── Sheet 2: Differences ─────────────────────────────────────────────────
    ws_diff = wb.create_sheet("Differences")

    headers = ["Employee Name", "Column", "File 1 Value", "File 2 Value", "Diff Type"]
    ws_diff.append(headers)
    for cell in ws_diff[1]:
        cell.font = _HEADER_FONT

    for diff in diffs:
        row_data = [
            diff.employee_name,
            diff.column,
            diff.val_file1,
            diff.val_file2,
            diff.diff_type,
        ]
        ws_diff.append(row_data)
        fill = _FILLS.get(diff.diff_type)
        if fill:
            for cell in ws_diff[ws_diff.max_row]:
                cell.fill = fill

    _auto_fit_columns(ws_diff)

    # Freeze header row
    ws_diff.freeze_panes = "A2"

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf
