# Payroll Excel Comparator — Build Checklist

## Steps
- [x] Step 1 — Scaffold (requirements.txt, dirs, __init__.py)
- [x] Step 2 — src/loader.py
- [x] Step 3 — src/matcher.py
- [x] Step 4 — src/differ.py
- [x] Step 5 — src/reporter.py
- [x] Step 6 — app.py
- [x] Step 7 — tests/conftest.py + tests/test_differ.py

## Verification (user to run)
```
pip install -r requirements.txt
pytest tests/ -v
streamlit run app.py
```

## Review
All files written. Python not accessible via bash shell in this environment —
tests must be run by the user from a terminal with Python on PATH.
