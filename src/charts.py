# src/charts.py
from __future__ import annotations
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

WEEKDAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

def calendar_heatmap(daily_df: pd.DataFrame, title: str = "Calendar Heatmap"):
    """daily_df columns: date, accepted (int)"""
    if daily_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No data yet")
        return fig

    df = daily_df.copy()
    df["date"] = pd.to_datetime(df["date"])
    start = df["date"].min()
    # Align to Monday
    start = start - pd.to_timedelta(start.weekday(), unit="D")
    end = df["date"].max()
    all_days = pd.date_range(start, end, freq="D")

    base = pd.DataFrame({"date": all_days})
    merged = base.merge(df[["date","accepted"]], on="date", how="left").fillna(0)
    merged["dow"] = merged["date"].dt.weekday
    merged["week"] = ((merged["date"] - start).dt.days // 7).astype(int)
    z = np.zeros((7, merged["week"].max()+1))
    z[:] = np.nan
    for _, r in merged.iterrows():
        z[int(r["dow"]), int(r["week"])] = r["accepted"]
    # Month labels
    week_to_month = merged.groupby("week")["date"].min().dt.strftime("%b %Y")

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=list(range(z.shape[1])),
        y=WEEKDAYS,
        coloraxis="coloraxis",
        hovertemplate="Week %{x}<br>Day %{y}<br>Solved %{z}<extra></extra>"
    ))
    fig.update_layout(
        title=title,
        xaxis=dict(
            tickmode="array",
            tickvals=list(range(z.shape[1])),
            ticktext=week_to_month.values.tolist(),
            showgrid=False,
            showline=False
        ),
        yaxis=dict(autorange="reversed", showgrid=False, showline=False),
        coloraxis=dict(colorscale="Viridis"),
        margin=dict(l=20,r=20,t=60,b=20),
        height=260
    )
    return fig

def bar_by_dict(d: dict, title: str, x_title: str, y_title: str):
    if not d:
        fig = go.Figure()
        fig.update_layout(title="No data")
        return fig
    ser = pd.Series(d)
    fig = px.bar(ser, x=ser.index, y=ser.values, title=title)
    fig.update_layout(xaxis_title=x_title, yaxis_title=y_title, height=320, margin=dict(l=20,r=20,t=60,b=20))
    return fig

def weekly_trend_line(weekly_df: pd.DataFrame, title: str = "Problems solved per week"):
    if weekly_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No data")
        return fig
    fig = px.line(weekly_df, x="week", y="accepted", markers=True, title=title)
    fig.update_layout(xaxis_title="Week starting", yaxis_title="Solved", height=320, margin=dict(l=20,r=20,t=60,b=20))
    return fig

def rolling7_line(roll_df: pd.DataFrame, title: str = "7-day rolling solves"):
    if roll_df.empty:
        fig = go.Figure()
        fig.update_layout(title="No data")
        return fig
    fig = px.line(roll_df, x="date", y="rolling7", markers=False, title=title)
    fig.update_layout(xaxis_title="Date", yaxis_title="Rolling 7-day solves", height=320, margin=dict(l=20,r=20,t=60,b=20))
    return fig
