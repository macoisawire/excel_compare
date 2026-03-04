"""Payroll Excel Comparator — Streamlit entry point."""

from __future__ import annotations

import streamlit as st
import pandas as pd

from src.loader import load_workbook_sheets, load_sheet
from src.differ import compute_diffs
from src.matcher import detect_name_column
from src.reporter import create_report

st.set_page_config(page_title="Payroll Comparator", page_icon="📊", layout="wide")
st.title("📊 Payroll Excel Comparator")
st.caption("All processing is local — no data is uploaded or transmitted anywhere.")

# ── Sidebar: file uploaders ───────────────────────────────────────────────────
with st.sidebar:
    st.header("Upload Files")
    file1 = st.file_uploader("Payroll Summary (File 1)", type=["xlsx", "xls"], key="file1")
    file2 = st.file_uploader("Wages Summary (File 2)", type=["xlsx", "xls"], key="file2")

# ── Helper: load sheets with error handling ───────────────────────────────────
@st.cache_data(show_spinner="Reading workbook…")
def cached_load_sheets(file_bytes: bytes, file_name: str) -> dict[str, pd.DataFrame]:
    try:
        return load_workbook_sheets(file_bytes)
    except ValueError as exc:
        st.error(f"Could not read **{file_name}**: {exc}")
        return {}


# ── Main area ─────────────────────────────────────────────────────────────────
if file1 is None or file2 is None:
    st.info("Upload both files in the sidebar to get started.")
    st.stop()

bytes1 = file1.read()
bytes2 = file2.read()

sheets1 = cached_load_sheets(bytes1, file1.name)
sheets2 = cached_load_sheets(bytes2, file2.name)

if not sheets1 or not sheets2:
    st.stop()

st.subheader("Sheet Selection")
col_a, col_b = st.columns(2)

with col_a:
    st.markdown(f"**File 1:** `{file1.name}`")
    sheet1_choice = st.selectbox(
        "Select sheet",
        options=list(sheets1.keys()),
        key="sheet1",
        label_visibility="collapsed",
    )

with col_b:
    st.markdown(f"**File 2:** `{file2.name}`")
    sheet2_choice = st.selectbox(
        "Select sheet",
        options=list(sheets2.keys()),
        key="sheet2",
        label_visibility="collapsed",
    )

# Load the selected sheets (re-uses cached bytes)
@st.cache_data(show_spinner="Loading sheet…")
def cached_load_sheet(file_bytes: bytes, sheet_name: str) -> pd.DataFrame | None:
    try:
        return load_sheet(file_bytes, sheet_name)
    except ValueError as exc:
        st.warning(str(exc))
        return None


df1 = cached_load_sheet(bytes1, sheet1_choice)
df2 = cached_load_sheet(bytes2, sheet2_choice)

if df1 is None or df2 is None:
    st.stop()

# ── Name column override ──────────────────────────────────────────────────────
st.subheader("Name Column (auto-detected)")
col_c, col_d = st.columns(2)

def _try_detect(df: pd.DataFrame, label: str) -> str | None:
    try:
        return detect_name_column(df)
    except ValueError:
        return None

auto1 = _try_detect(df1, "File 1")
auto2 = _try_detect(df2, "File 2")

with col_c:
    name_col1 = st.selectbox(
        f"Name column — File 1",
        options=list(df1.columns),
        index=list(df1.columns).index(auto1) if auto1 and auto1 in df1.columns else 0,
        key="name_col1",
    )

with col_d:
    name_col2 = st.selectbox(
        f"Name column — File 2",
        options=list(df2.columns),
        index=list(df2.columns).index(auto2) if auto2 and auto2 in df2.columns else 0,
        key="name_col2",
    )

# ── Run comparison ────────────────────────────────────────────────────────────
st.divider()
run = st.button("▶ Run Comparison", type="primary", use_container_width=True)

if run:
    with st.spinner("Comparing…"):
        try:
            diffs = compute_diffs(df1, df2, name_col1=name_col1, name_col2=name_col2)
        except Exception as exc:
            st.error(f"Comparison failed: {exc}")
            st.stop()
    st.session_state["diffs"] = diffs
    st.session_state["filename1"] = file1.name
    st.session_state["filename2"] = file2.name

# ── Results ───────────────────────────────────────────────────────────────────
if "diffs" not in st.session_state:
    st.stop()

diffs = st.session_state["diffs"]

if not diffs:
    st.success("✅ No differences found — the two sheets match on all mapped columns.")
    st.stop()

# Metrics
total_employees = len(df1)
value_count = sum(1 for d in diffs if d.diff_type == "VALUE")
type_count = sum(1 for d in diffs if d.diff_type == "TYPE")
missing_count = sum(1 for d in diffs if d.diff_type == "MISSING")
new_count = sum(1 for d in diffs if d.diff_type == "NEW")

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Employees (File 1)", total_employees)
m2.metric("Total Diffs", len(diffs))
m3.metric("Value Diffs", value_count)
m4.metric("Missing", missing_count)
m5.metric("New", new_count)

st.divider()

# Filters
st.subheader("Filter Results")
fc1, fc2 = st.columns([1, 2])
with fc1:
    type_filter = st.multiselect(
        "Diff type",
        options=["VALUE", "TYPE", "MISSING", "NEW"],
        default=["VALUE", "TYPE", "MISSING", "NEW"],
    )
with fc2:
    name_filter = st.text_input("Employee name contains", placeholder="e.g. Smith")

# Build DataFrame for display
diff_rows = [
    {
        "Employee Name": d.employee_name,
        "Column": d.column,
        "File 1 Value": d.val_file1,
        "File 2 Value": d.val_file2,
        "Diff Type": d.diff_type,
    }
    for d in diffs
]
diff_df = pd.DataFrame(diff_rows)

# Apply filters
if type_filter:
    diff_df = diff_df[diff_df["Diff Type"].isin(type_filter)]
if name_filter.strip():
    diff_df = diff_df[
        diff_df["Employee Name"].str.contains(name_filter.strip(), case=False, na=False)
    ]

st.dataframe(diff_df, use_container_width=True, hide_index=True)

# Download button
st.divider()
report_buf = create_report(
    diffs,
    st.session_state["filename1"],
    st.session_state["filename2"],
)
st.download_button(
    label="⬇ Download Excel Report",
    data=report_buf,
    file_name="payroll_diff_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    type="primary",
)
