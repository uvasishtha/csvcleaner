"""CSV Clinic - Interactive Data Quality & Cleaning Tool.

A browser-based Streamlit application that lets users upload a CSV, inspect a
comprehensive data quality report, selectively clean the dataset, and download
the results. No login, no database, no external services.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.data_loader import load_csv
from src.profiler import overview_metrics, format_memory, column_statistics, preview_rows
from src.missing_values import missing_by_column, missing_summary
from src.duplicate_detection import duplicate_summary, remove_duplicates, get_duplicate_rows
from src.outlier_detection import detect_outliers_dataframe, total_outlier_count
from src.type_detection import analyze_types
from src.cleaning import CleaningSession, preview_impact
from src.visualizations import (
    missing_values_bar,
    box_plot,
    histogram,
    categorical_bar,
    before_after_comparison,
)
from src.export import dataframe_to_csv_bytes, build_report, report_to_json, report_to_csv_rows

PAGE_TITLE = "CSV Clinic"
PAGE_ICON = "🩺"

CUSTOM_CSS = """
<style>
:root {
  --bg: #faf7f3;
  --card: #ffffff;
  --ink: #3b3b3b;
  --muted: #6b6b6b;
  --accent: #c48b6b;
  --accent-dark: #a66d4f;
  --border: #e8e0d6;
  --success: #8fa38f;
}

html, body, [data-testid="stAppViewContainer"] {
  background-color: var(--bg) !important;
  color: var(--ink) !important;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
[data-testid="stAppViewContainer"] > .main {
  background-color: var(--bg) !important;
}
header[data-testid="stHeader"] { visibility: hidden; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stSidebar"] {
  background-color: #ffffff !important;
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }
h1, h2, h3 { color: var(--ink); letter-spacing: -0.02em; }
h1 { font-size: 2rem; }
h2 { font-size: 1.35rem; margin-top: 1.5rem; }
.muted { color: var(--muted); font-size: 0.875rem; }

div[data-testid="stMetric"] {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1rem 1.25rem;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  font-size: 1.75rem; font-weight: 700; color: var(--ink);
}
div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
  font-size: 0.85rem; color: var(--muted);
  text-transform: uppercase; letter-spacing: 0.05em;
}

.stButton > button {
  background-color: var(--accent); color: #ffffff; border: none;
  border-radius: 6px; padding: 0.55rem 1.1rem; font-weight: 600; font-size: 0.95rem;
}
.stButton > button:hover { background-color: var(--accent-dark); }

.section-card {
  background: var(--card); border: 1px solid var(--border);
  border-radius: 12px; padding: 1.25rem 1.5rem; margin: 1rem 0;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.section-card h3 { margin-top: 0; font-size: 1.1rem; }

.upload-zone {
  border: 2px dashed var(--border); border-radius: 12px;
  padding: 3rem 2rem; text-align: center; background: var(--card); margin: 1rem 0;
}
.upload-zone h2 { margin: 0 0 0.5rem 0; font-size: 1.5rem; }
.upload-zone p { color: var(--muted); margin: 0; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def init_session_state() -> None:
    defaults = {
        "df_original": None,
        "df_working": None,
        "cleaning_session": None,
        "metadata": None,
        "filename": None,
        "file_uploaded": False,
        "cleaning_applied": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_session() -> None:
    for key in ["df_original", "df_working", "cleaning_session", "metadata",
                "filename", "file_uploaded", "cleaning_applied"]:
        st.session_state[key] = False if key in ("file_uploaded", "cleaning_applied") else None

# --------------------------------------------------------------------------- #
# Landing page
# --------------------------------------------------------------------------- #

def render_landing() -> None:
    st.markdown(
        f"""
        <div style="padding-top: 1rem;">
          <h1 style="margin-bottom: 0.25rem;">{PAGE_ICON} {PAGE_TITLE}</h1>
          <p class="muted" style="font-size: 1.1rem; margin-bottom: 2rem;">
            Find the problems in your data before they become problems in your analysis.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container():
        st.markdown('<div class="upload-zone">', unsafe_allow_html=True)
        st.markdown("### Upload your CSV file")
        uploaded = st.file_uploader(
            "Drag and drop a CSV file or browse your computer",
            type=["csv"],
            label_visibility="collapsed",
            accept_multiple_files=False,
            key="file_uploader",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    if uploaded is not None:
        _handle_upload(uploaded)
        return

    st.markdown("### What CSV Clinic can do")
    caps = [
        ("Missing values", "Detect columns with high missingness and choose how to fill or drop them."),
        ("Duplicate rows", "Spot fully duplicated records and remove them with one click."),
        ("Outliers", "Use the IQR method to find potential anomalies in numeric columns."),
        ("Data types", "Identify mixed or inconsistent columns and suggest conversions."),
        ("Clean & preview", "Apply only the cleaning operations you want, then preview before/after."),
        ("Export", "Download the cleaned dataset plus a JSON/CSV quality report."),
    ]
    cols = st.columns(3)
    for i, (title, desc) in enumerate(caps):
        with cols[i % 3]:
            st.markdown(
                f"""
                <div class="section-card" style="padding:1rem 1.25rem; height:140px;">
                  <div style="font-weight:700; color:#c48b6b; margin-bottom:0.35rem;">{title}</div>
                  <div class="muted" style="font-size:0.9rem;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="muted" style="margin-top:2rem; padding-top:1rem; border-top:1px solid var(--border);">
          <strong>Privacy:</strong> Your data is processed entirely in your browser session. Nothing is
          saved to a server, no account is required, and no external services are used.
        </div>
        """,
        unsafe_allow_html=True,
    )


def _handle_upload(uploaded_file) -> None:
    try:
        file_bytes = uploaded_file.getvalue()
        df, metadata = load_csv(file_bytes, uploaded_file.name)
    except ValueError as exc:
        st.error(str(exc))
        return

    st.session_state.df_original = df
    st.session_state.df_working = df.copy()
    st.session_state.cleaning_session = CleaningSession(df)
    st.session_state.metadata = metadata
    st.session_state.filename = uploaded_file.name
    st.session_state.file_uploaded = True
    st.session_state.cleaning_applied = False
    st.rerun()

# --------------------------------------------------------------------------- #
# Sidebar navigation
# --------------------------------------------------------------------------- #

def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding: 1rem 0 1.5rem 0;">
              <div style="font-weight:800; font-size:1.25rem; color:#c48b6b;">
                {PAGE_ICON} {PAGE_TITLE}
              </div>
              <div class="muted" style="font-size:0.8rem; margin-top:0.25rem;">
                Data Quality & Cleaning
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.session_state.file_uploaded and st.session_state.df_original is not None:
            st.markdown(f"**File:** `{st.session_state.filename}`")
            meta = st.session_state.metadata or {}
            st.caption(f"{meta.get('row_count', 0)} rows × {meta.get('column_count', 0)} columns")
            st.divider()

            section = st.radio(
                "Go to",
                ["Overview", "Quality Analysis", "Cleaning", "Export"],
                index=0,
                label_visibility="collapsed",
            )
            st.divider()

            if st.button("Upload a different file", use_container_width=True):
                reset_session()
                st.rerun()
        else:
            section = "Home"
            st.info("Upload a CSV file to get started.")

    return section

# --------------------------------------------------------------------------- #
# Section: Overview
# --------------------------------------------------------------------------- #

def render_overview() -> None:
    df: pd.DataFrame = st.session_state.df_working
    meta = st.session_state.metadata or {}

    st.markdown("## Dataset Overview")
    st.caption("A high-level snapshot of the uploaded dataset.")

    metrics = overview_metrics(df)

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.metric("Total rows", f"{metrics['total_rows']:,}")
    with c2:
        st.metric("Total columns", f"{metrics['total_columns']:,}")
    with c3:
        st.metric("Missing values", f"{metrics['total_missing']:,}")
    with c4:
        st.metric("Duplicate rows", f"{metrics['duplicate_rows']:,}")
    with c5:
        st.metric("Complete rows", f"{metrics['complete_rows']:,}")
    with c6:
        st.metric("Memory usage", format_memory(metrics["memory_usage"]))

    st.markdown("### First 10 rows")
    st.dataframe(preview_rows(df, 10), use_container_width=True, hide_index=True)

    with st.expander("Column statistics", expanded=False):
        stats = column_statistics(df)
        if stats:
            stats_df = pd.DataFrame(stats)
            st.dataframe(stats_df, use_container_width=True, hide_index=True)
        else:
            st.info("No column statistics available.")

# --------------------------------------------------------------------------- #
# Section: Quality Analysis
# --------------------------------------------------------------------------- #

def render_quality_analysis() -> None:
    df: pd.DataFrame = st.session_state.df_working

    st.markdown("## Data Quality Analysis")
    st.caption("Explore missing values, duplicates, outliers, and data types.")

    # ---- Missing values ----
    st.markdown("### Missing Values")
    mv_summary = missing_summary(df)
    mv_df = missing_by_column(df)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total missing cells", f"{mv_summary['total_missing']:,}")
    with c2:
        st.metric("Overall missingness", f"{mv_summary['overall_missing_pct']}%")
    with c3:
        st.metric("Columns with missing", f"{mv_summary['columns_with_missing']}")

    if not mv_df.empty:
        st.plotly_chart(missing_values_bar(mv_df), use_container_width=True)
        st.markdown("#### Missing value table (sortable)")
        st.dataframe(mv_df, use_container_width=True, hide_index=True)

        high = mv_summary["high_missing_columns"]
        if high:
            st.warning(
                "Columns with particularly high missingness (>50%): "
                + ", ".join(f"`{c}`" for c in high)
            )
    else:
        st.info("No missing-value data to display.")

    st.divider()

    # ---- Duplicates ----
    st.markdown("### Duplicate Detection")
    dup = duplicate_summary(df)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Duplicate rows", f"{dup['duplicate_rows']:,}")
    with c2:
        st.metric("Duplicate %", f"{dup['duplicate_pct']}%")
    with c3:
        st.metric("Would remove", f"{dup['will_remove']:,}")

    if dup["duplicate_rows"] > 0:
        st.info(
            f"There are {dup['duplicate_rows']} duplicated row(s) "
            f"({dup['duplicate_pct']}% of the dataset). "
            f"Removing duplicates would delete {dup['will_remove']} extra copy/copies."
        )
        with st.expander("Preview duplicated rows", expanded=False):
            st.dataframe(get_duplicate_rows(df).head(20), use_container_width=True, hide_index=True)
    else:
        st.success("No fully duplicated rows found.")
    st.divider()

    # ---- Outliers ----
    st.markdown("### Outlier Detection (IQR Method)")
    st.caption(
        "Outliers are potential anomalies, not necessarily errors. "
        "The IQR method flags values below Q1 − 1.5×IQR or above Q3 + 1.5×IQR."
    )
    outlier_results = detect_outliers_dataframe(df)
    total_outliers = total_outlier_count(df)
    numeric_cols = [r["column"] for r in outlier_results]

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Numeric columns scanned", f"{len(numeric_cols)}")
    with c2:
        st.metric("Potential outliers", f"{total_outliers:,}")

    if outlier_results:
        ot_df = pd.DataFrame(
            [
                {
                    "column": r["column"],
                    "q1": r["q1"],
                    "q3": r["q3"],
                    "iqr": r["iqr"],
                    "lower_bound": r["lower_bound"],
                    "upper_bound": r["upper_bound"],
                    "outlier_count": r["outlier_count"],
                    "outlier_pct": r["outlier_pct"],
                }
                for r in outlier_results
            ]
        )
        st.dataframe(ot_df, use_container_width=True, hide_index=True)

        st.markdown("#### Box plots by column")
        selected_ot_col = st.selectbox(
            "Select a column to visualize",
            options=numeric_cols,
            key="outlier_box_col",
        )
        if selected_ot_col:
            st.plotly_chart(box_plot(df, selected_ot_col), use_container_width=True)
    else:
        st.info("No numeric columns available for outlier detection.")

    st.divider()

    # ---- Data types ----
    st.markdown("### Data Type Analysis")
    type_results = analyze_types(df)
    type_df = pd.DataFrame(type_results)
    if not type_df.empty:
        st.dataframe(
            type_df[["column", "detected_type", "numeric_ratio", "datetime_ratio",
                     "is_mixed", "suggested_conversion", "unique_count"]],
            use_container_width=True,
            hide_index=True,
        )
        mixed = [r for r in type_results if r["is_mixed"]]
        suggestions = [r for r in type_results if r["suggested_conversion"]]
        if mixed:
            st.warning(
                "Columns with mixed/inconsistent values: "
                + ", ".join(f"`{r['column']}`" for r in mixed)
            )
        if suggestions:
            st.info(
                "Suggested conversions: "
                + ", ".join(f"`{r['column']}` → {r['suggested_conversion']}" for r in suggestions)
            )
    else:
        st.info("No type data available.")

# --------------------------------------------------------------------------- #
# Section: Cleaning
# --------------------------------------------------------------------------- #

def render_cleaning() -> None:
    st.markdown("## Interactive Data Cleaning")
    st.caption(
        "Select the cleaning operations you want to apply. The original dataset "
        "is never modified — changes are made on a working copy."
    )

    session: CleaningSession = st.session_state.cleaning_session
    working = st.session_state.df_working

    # ---- Operation selection ----
    st.markdown("### Choose cleaning operations")

    ops = [
        ("remove_duplicates", "Remove duplicate rows", "Removes fully duplicated rows (keeps first occurrence)."),
        ("drop_columns_missing", "Drop columns with excessive missing values", "Drops columns where >50% of values are missing."),
        ("remove_rows_missing", "Remove rows containing missing values", "Deletes any row that has at least one missing value."),
        ("fill_numeric_mean", "Fill numeric missing values with mean", "Fills missing values in numeric columns using the column mean."),
        ("fill_numeric_median", "Fill numeric missing values with median", "Fills missing values in numeric columns using the column median."),
        ("fill_categorical_mode", "Fill categorical missing values with mode", "Fills missing values in categorical columns using the most frequent value."),
        ("fill_custom", "Fill missing values with a custom value", "Fills all missing cells with a value you provide."),
        ("convert_columns", "Convert columns to numeric or datetime", "Coerces selected columns to a target type; unconvertible values become missing."),
    ]

    selected_ops = []
    for op_id, label, desc in ops:
        col1, col2 = st.columns([0.18, 0.82])
        with col1:
            checked = st.checkbox(label, key=f"op_{op_id}", value=False)
        with col2:
            st.caption(desc)
        if checked:
            selected_ops.append((op_id, label))

    # ---- Parameters for specific ops ----
    custom_value = ""
    convert_cols = []
    convert_type = "numeric"
    drop_threshold = 50.0

    for op_id, _label in selected_ops:
        if op_id == "fill_custom":
            custom_value = st.text_input("Custom fill value", value="", key="op_custom_value")
        elif op_id == "drop_columns_missing":
            drop_threshold = st.slider(
                "Drop columns with missing % above", 0, 100, 50, key="op_drop_threshold"
            )
        elif op_id == "convert_columns":
            all_cols = list(working.columns)
            convert_cols = st.multiselect("Select columns to convert", options=all_cols, key="op_convert_cols")
            convert_type = st.selectbox("Convert to", options=["numeric", "datetime"], key="op_convert_type")
    # ---- Preview & apply ----
    st.markdown("### Preview before applying")

    if selected_ops:
        for op_id, label in selected_ops:
            if op_id == "fill_custom":
                p = {"value": custom_value}
            elif op_id == "drop_columns_missing":
                p = {"threshold": float(drop_threshold)}
            elif op_id == "convert_columns":
                p = {"columns": convert_cols, "to_type": convert_type}
            else:
                p = {}
            info = preview_impact(session, op_id, p)
            if info["success"]:
                msg = info.get("message", "")
                removed = info.get("removed_count", 0)
                st.info(f"**{label}:** {msg}" + (f" ({removed} row(s) removed)" if removed else ""))
            else:
                st.error(f"**{label}:** {info.get('message', '')}")

    col_apply, col_reset = st.columns(2)
    with col_apply:
        if st.button(
            "Apply selected operations",
            use_container_width=True,
            disabled=not selected_ops,
            type="primary",
        ):
            _apply_selected(
                session, selected_ops, custom_value, drop_threshold, convert_cols, convert_type
            )
    with col_reset:
        if st.button("Reset working copy", use_container_width=True):
            session.reset()
            st.session_state.df_working = session.working.copy()
            st.session_state.cleaning_applied = False
            st.success("Working copy reset to original.")
            st.rerun()

    # ---- History ----
    history = session.applied_operations()
    if history:
        st.markdown("### Cleaning operations applied")
        for h in history:
            st.markdown(
                f"""
                <div class="section-card" style="padding:0.6rem 1rem; margin-bottom:0.5rem;">
                  <div style="font-weight:600;">{h.get('operation','').replace('_',' ').title()}</div>
                  <div class="muted" style="font-size:0.85rem;">{h.get('message','')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.caption(
            f"Working copy now has {len(st.session_state.df_working)} rows × "
            f"{len(st.session_state.df_working.columns)} columns "
            f"(original: {len(st.session_state.df_original)} rows × "
            f"{len(st.session_state.df_original.columns)} columns)."
        )

    # ---- Working copy preview ----
    st.markdown("### Working copy preview")
    st.dataframe(st.session_state.df_working.head(10), use_container_width=True, hide_index=True)


def _apply_selected(session, selected_ops, custom_value, drop_threshold,
                    convert_cols, convert_type) -> None:
    applied_any = False
    for op_id, _label in selected_ops:
        if op_id == "fill_custom":
            p = {"value": custom_value}
        elif op_id == "drop_columns_missing":
            p = {"threshold": float(drop_threshold)}
        elif op_id == "convert_columns":
            p = {"columns": convert_cols, "to_type": convert_type}
        else:
            p = {}
        info = session.apply(op_id, p)
        if info["success"]:
            applied_any = True

    st.session_state.df_working = session.working.copy()
    st.session_state.cleaning_applied = True
    if applied_any:
        st.success("Cleaning operations applied to the working copy.")
    else:
        st.info("No changes were made.")
    st.rerun()

# --------------------------------------------------------------------------- #
# Section: Export
# --------------------------------------------------------------------------- #

def render_export() -> None:
    st.markdown("## Export Results")
    st.caption("Download your cleaned dataset and the data quality report.")

    original_df: pd.DataFrame = st.session_state.df_original
    cleaned_df: pd.DataFrame = st.session_state.df_working
    session: CleaningSession = st.session_state.cleaning_session
    filename = st.session_state.filename or "dataset"

    # Metrics for before/after
    before_metrics = overview_metrics(original_df)
    after_metrics = overview_metrics(cleaned_df)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Original rows", f"{before_metrics['total_rows']:,}")
    with c2:
        st.metric("Cleaned rows", f"{after_metrics['total_rows']:,}")
    with c3:
        st.metric("Rows removed", f"{before_metrics['total_rows'] - after_metrics['total_rows']:,}")

    st.plotly_chart(before_after_comparison(before_metrics, after_metrics), use_container_width=True)

    st.markdown("### Downloads")

    # Cleaned CSV
    csv_bytes = dataframe_to_csv_bytes(cleaned_df)
    st.download_button(
        label="Download cleaned CSV",
        data=csv_bytes,
        file_name=f"cleaned_{filename}",
        mime="text/csv",
        use_container_width=True,
    )

    # Build report
    mv_summary = missing_summary(cleaned_df)
    dup_summary = duplicate_summary(cleaned_df)
    outlier_results = detect_outliers_dataframe(cleaned_df)
    type_results = analyze_types(cleaned_df)

    outlier_stats = {
        "total_outlier_count": total_outlier_count(cleaned_df),
        "columns": [
            {
                "column": r["column"],
                "outlier_count": r["outlier_count"],
                "outlier_pct": r["outlier_pct"],
                "lower_bound": r["lower_bound"],
                "upper_bound": r["upper_bound"],
            }
            for r in outlier_results
        ],
    }
    type_stats = {
        "columns": [
            {
                "column": r["column"],
                "detected_type": r["detected_type"],
                "numeric_ratio": r["numeric_ratio"],
                "datetime_ratio": r["datetime_ratio"],
                "is_mixed": r["is_mixed"],
                "suggested_conversion": r["suggested_conversion"],
            }
            for r in type_results
        ],
    }

    report = build_report(
        original_df=original_df,
        cleaned_df=cleaned_df,
        missing_stats=mv_summary,
        duplicate_stats=dup_summary,
        outlier_stats=outlier_stats,
        type_stats=type_stats,
        cleaning_history=session.applied_operations(),
        filename=filename,
    )

    report_json = report_to_json(report)
    st.download_button(
        label="Download quality report (JSON)",
        data=report_json,
        file_name=f"quality_report_{filename.rsplit('.', 1)[0]}.json",
        mime="application/json",
        use_container_width=True,
    )

    # CSV summary
    summary_rows = report_to_csv_rows(report)
    summary_df = pd.DataFrame(summary_rows[1:], columns=summary_rows[0])
    summary_csv = dataframe_to_csv_bytes(summary_df)
    st.download_button(
        label="Download quality summary (CSV)",
        data=summary_csv,
        file_name=f"quality_summary_{filename.rsplit('.', 1)[0]}.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.markdown("### Cleaned data preview")
    st.dataframe(cleaned_df.head(10), use_container_width=True, hide_index=True)


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #

def main() -> None:
    init_session_state()

    if not st.session_state.file_uploaded:
        render_landing()
        return

    section = render_sidebar()

    if section == "Overview":
        render_overview()
    elif section == "Quality Analysis":
        render_quality_analysis()
    elif section == "Cleaning":
        render_cleaning()
    elif section == "Export":
        render_export()


if __name__ == "__main__":
    main()