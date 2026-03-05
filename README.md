# Payroll Excel Comparator

A local Streamlit app that compares two monthly payroll Excel workbooks and reports differences. Runs entirely on your machine — no data is ever uploaded or transmitted anywhere.

## What it does

Upload two Excel files (a Payroll Summary from your payroll provider and an internal Wages Summary), select the sheets to compare, and click **Run Comparison**. The app:

- Matches employees by name across both files, handling title prefixes (Mr/Mrs/Miss/Ms/Dr) and minor spelling differences via fuzzy matching
- Aligns columns using a known mapping between the two file formats
- Reports every difference found: wrong values, type mismatches, employees present in one file but missing from the other
- Shows a filterable results table with summary metrics
- Lets you download a colour-coded `.xlsx` diff report

---

## Option A — Run directly with Python

For developers or anyone with Python already installed.

**Requirements:** Python 3.11+

```bash
# 1. Clone the repo
git clone https://github.com/macoisawire/excel_compare.git
cd excel_compare

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Launch the app
python -m streamlit run app.py
```

The app opens automatically in your browser at `http://localhost:8501`.

---

## Option B — Distribute to a non-technical user (Windows)

This packages the app with an embedded Python runtime so the recipient needs to install nothing.

### Step 1 — Build the distributable (developer, run once)

From the repo root, run:

```
build_dist.bat
```

This will:
1. Download the official Python 3.12 embeddable runtime from python.org
2. Bootstrap pip and install all dependencies into that runtime
3. Copy the app files into `dist\Payroll Comparator\`

When it finishes it prints: *"Done — zip `dist\Payroll Comparator\` and send it."*

> Requires an internet connection and PowerShell 5+ (both standard on Windows 10/11).

### Step 2 — Send to the user

Zip the `dist\Payroll Comparator\` folder and send it (email, shared drive, USB, etc.). Zipped size is roughly 150–200 MB.

### Step 3 — User runs the app

The user:
1. Unzips the folder anywhere they like
2. Double-clicks `run.bat`

On first launch, packages are verified and the browser opens automatically. On subsequent launches it starts immediately.

---

## Running tests

```bash
pytest tests/ -v
```

---

## Project structure

```
excel_compare/
├── app.py                  # Streamlit entry point
├── requirements.txt
├── run.bat                 # End-user launcher (included in distributable)
├── build_dist.bat          # Developer build script
├── src/
│   ├── loader.py           # Load and normalise Excel sheets into DataFrames
│   ├── matcher.py          # Fuzzy name matching + column mapping
│   ├── differ.py           # Core diff engine
│   └── reporter.py         # Export diff results to .xlsx report
└── tests/
    └── test_differ.py
```
