"""Plotly visualizations for CSV Clinic."""

from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# A warm, neutral color palette consistent with the product design direction.
PALETTE = ["#C48B6B", "#8FA38F", "#D8B49E", "#7A5C4C", "#B99478", "#A9A9A9"]


def missing_values_bar(mv_df: pd.DataFrame) -> go.Figure:
    """Bar chart of missing-value percentage by column."""
    if mv_df.empty:
        return go.Figure()
    fig = px.bar(
        mv_df,
        x="column",
        y="missing_pct",
        labels={"missing_pct": "Missing values (%)", "column": "Column"},
        title="Missing Values by Column",
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(
        xaxis_tickangle=-45,
        height=420,
        margin=dict(t=60, b=120, l=60, r=40),
        showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_traces(marker_line_width=0)
    return fig


def box_plot(df: pd.DataFrame, column: str) -> go.Figure:
    """Box plot for a single numeric column to visualize outliers."""
    numeric = pd.to_numeric(df[column], errors="coerce").dropna()
    fig = go.Figure()
    fig.add_trace(
        go.Box(
            y=numeric,
            name=column,
            marker_color=PALETTE[0],
            boxpoints="outliers",
            jitter=0.3,
            pointpos=-1.8,
        )
    )
    fig.update_layout(
        title=f"Distribution of {column} (Box Plot)",
        yaxis_title=column,
        height=420,
        margin=dict(t=60, b=60, l=60, r=40),
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def histogram(df: pd.DataFrame, column: str) -> go.Figure:
    """Histogram for a numeric column distribution."""
    numeric = pd.to_numeric(df[column], errors="coerce").dropna()
    fig = px.histogram(
        numeric,
        title=f"Distribution of {column}",
        color_discrete_sequence=[PALETTE[1]],
    )
    fig.update_layout(
        xaxis_title=column,
        yaxis_title="Count",
        height=420,
        margin=dict(t=60, b=60, l=60, r=40),
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def categorical_bar(df: pd.DataFrame, column: str, top_n: int = 10) -> go.Figure:
    """Bar chart of the top-N most frequent categorical values."""
    series = df[column].dropna()
    vc = series.value_counts().head(top_n)
    if vc.empty:
        return go.Figure()
    fig = px.bar(
        x=vc.index.astype(str),
        y=vc.values,
        labels={"x": column, "y": "Count"},
        title=f"Top Values in {column}",
        color_discrete_sequence=[PALETTE[2]],
    )
    fig.update_layout(
        xaxis_tickangle=-45,
        height=420,
        margin=dict(t=60, b=120, l=60, r=40),
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    fig.update_traces(marker_line_width=0)
    return fig


def before_after_comparison(before_metrics: dict, after_metrics: dict) -> go.Figure:
    """Bar chart comparing a metric before and after cleaning."""
    metrics = ["total_rows", "total_columns", "total_missing", "duplicate_rows"]
    labels = ["Rows", "Columns", "Missing Cells", "Duplicate Rows"]
    before_vals = [before_metrics.get(m, 0) for m in metrics]
    after_vals = [after_metrics.get(m, 0) for m in metrics]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Before",
            x=labels,
            y=before_vals,
            marker_color=PALETTE[4],
        )
    )
    fig.add_trace(
        go.Bar(
            name="After",
            x=labels,
            y=after_vals,
            marker_color=PALETTE[1],
        )
    )
    fig.update_layout(
        title="Before vs After Cleaning",
        barmode="group",
        height=420,
        margin=dict(t=60, b=60, l=60, r=40),
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig