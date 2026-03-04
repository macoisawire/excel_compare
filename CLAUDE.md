# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Project: Payroll Excel Comparator

A local Streamlit app that compares two monthly payroll Excel workbooks and reports differences. Runs entirely on-device — no data is ever uploaded or transmitted anywhere.

## Stack
- Python 3.11+
- `streamlit` — UI framework (runs in browser, executes locally)
- `openpyxl` — Excel reading and output writing
- `pandas` — data diffing and alignment
- `rapidfuzz` — fuzzy name matching (handles title prefixes like Mr/Mrs/Miss)

## Commands
- `pip install -r requirements.txt` — install dependencies
- `streamlit run app.py` — launch the app (opens automatically in browser)
- `pytest tests/` — run tests

## Project Structure
```
payroll-comparator/
├── app.py                  # Streamlit entry point
├── requirements.txt
├── src/
│   ├── loader.py           # Load and normalise Excel sheets into DataFrames
│   ├── matcher.py          # Fuzzy name matching logic
│   ├── differ.py           # Core diff engine
│   └── reporter.py         # Export diff results to .xlsx report
├── tests/
│   └── fixtures/           # Small sample .xlsx files for testing
└── CLAUDE.md
```

## Key Domain Knowledge
These two files are compared each month:
1. **Payroll Summary** (from payroll provider) — single sheet (`Sheet2`), ~19 columns, 3-row merged header, employee names include titles (Mr/Mrs/Miss/Ms/Dr)
2. **Wages Summary** (internal Amy file) — multiple sheets including `Mar 26`, `Feb 26`, `Jan 25` etc., ~35 columns, single header row, no titles in names

The user selects which sheets to compare via checkboxes in the UI.

## Sheet Loading Rules
- Display all available sheet names from both files as checkboxes
- Allow user to pick ONE sheet from each file to compare
- Load selected sheets; skip merged header rows by detecting the first row where column A or B contains a recognisable employee identifier (number or name)

## Name Matching Rules
- Employee names are the join key between the two files
- Strip title prefixes before matching: Mr, Mrs, Miss, Ms, Dr, Prof (case-insensitive)
- Use fuzzy matching (rapidfuzz, threshold ≥ 90) to handle minor spelling differences
- Flag employees that appear in one file but not the other as NEW or MISSING rows — do not silently drop them
- Never match on row position alone

## Column Mapping
The two files have different column names for equivalent data. Maintain a mapping dict in `src/matcher.py`. Initial known mappings (add more as discovered):
```python
COLUMN_MAP = {
    # payroll_summary_col : wages_summary_col
    "Net Pay":   "Net",
    "Income Tax (-)": "Tax",
    "Employee NIC (-)": "EE NI",
    "Employee Pension": "WPR Pen (EE)",
    "Employer Pension": "ER Pension",
    "Employer NIC": "ER NI",
    "Leave Pay": "Hol Pay",
}
```
Only compare columns that exist in the mapping. Unmapped columns should be ignored without error.

## Diff Rules
- Normalise before comparing: strip whitespace, treat `None` and empty string as equivalent, round floats to 2 decimal places
- Flag TYPE mismatches (e.g. `"1"` vs `1`) separately from VALUE mismatches
- A difference is only reported if the absolute numeric difference is > 0.01 (avoid float noise)
- Diff types: `VALUE`, `TYPE`, `MISSING` (row in file 1 but not file 2), `NEW` (row in file 2 but not file 1)

## UI Layout (Streamlit)
1. **Sidebar**: Upload File 1 (Payroll Summary), Upload File 2 (Wages Summary)
2. **Sheet selector**: After upload, show checkboxes/dropdowns for each file's sheets
3. **Run Comparison** button
4. **Results panel**:
   - Summary metrics: total employees compared, # differences found, # missing rows, # new rows
   - Filterable table of differences (filter by diff type, employee name)
   - Download button → exports a formatted `.xlsx` diff report
5. Show a clear message if no differences are found

## Excel Output Format
Two-sheet report:
1. **Summary** — counts by diff type, generated timestamp, file names used
2. **Differences** — columns: Employee Name | Column | File 1 Value | File 2 Value | Diff Type
   - VALUE rows highlighted yellow
   - TYPE rows highlighted orange
   - MISSING rows highlighted red
   - NEW rows highlighted green

## Important Rules
- NEVER modify or overwrite the user's input files
- All processing is in-memory; no temp files written to disk
- If a sheet has no data rows after skipping headers, show a clear warning rather than crashing
- Protect against: empty files, password-protected files, files with only merged cells

---

## Workflow Orchestration

### 1. Plan Mode Default
- Enter plan mode for ANY non-trivial task (3+ steps or architectural decisions)
- If something goes sideways, STOP and re-plan immediately — don't keep pushing
- Write plan to `tasks/todo.md` before writing any code
- Check in on the plan before starting implementation — but keep it brief, we're time-boxed

### 2. Self-Improvement Loop
- After ANY correction from the user: update `tasks/lessons.md` with the pattern
- Write rules that prevent the same mistake recurring
- Review `tasks/lessons.md` at the start of each session

### 3. Verification Before Done
- Never mark a task complete without proving it works
- Ask: *"Would a staff engineer approve this?"*
- Run the dev server and visually verify each step before moving on

### 4. Demand Elegance (Balanced)
- For non-trivial changes: pause and ask "is there a more elegant way?"
- If a fix feels hacky: implement the elegant solution instead
- Skip this for simple, obvious fixes — don't over-engineer

### 5. Autonomous Bug Fixing
- When given a bug: just fix it — no hand-holding needed
- Point at logs, errors, or broken UI — then resolve them

---

## Task Management

1. **Plan First**: Write plan to `tasks/todo.md` with checkable items
2. **Verify Plan**: Brief check-in before implementation (don't over-discuss)
3. **Track Progress**: Mark items complete as you go
4. **Explain Changes**: High-level summary at each step
5. **Document Results**: Add review section to `tasks/todo.md`
6. **Capture Lessons**: Update `tasks/lessons.md` after any correction

---

## Core Principles

- **Simplicity First**: Make every change as simple as possible. Minimal code impact.
- **No Laziness**: Find root causes. No temporary fixes. Senior developer standards.
- **Minimal Impact**: Only touch what's necessary. Avoid introducing bugs elsewhere.