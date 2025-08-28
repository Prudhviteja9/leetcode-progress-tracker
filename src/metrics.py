# src/metrics.py
from __future__ import annotations
from typing import List, Dict, Tuple
import pandas as pd
import numpy as np
from datetime import date, timedelta
from .models import Submission

def to_dataframe(subs: List[Submission]) -> pd.DataFrame:
    df = pd.DataFrame([s.model_dump() for s in subs])
    if df.empty:
        return pd.DataFrame(columns=["date","problem","status","difficulty","tags","source"])
    df["date"] = pd.to_datetime(df["date"]).dt.date
    # explode tags for easier tag metrics (keep original too)
    df["_tags"] = df["tags"].apply(lambda x: x if isinstance(x, list) else [])
    return df

def total_solved_unique(df: pd.DataFrame) -> int:
    if df.empty: return 0
    acc = df[df["status"]=="Accepted"]
    return acc.drop_duplicates(["problem"]).shape[0]

def difficulty_counts(df: pd.DataFrame) -> Dict[str, int]:
    if df.empty: return {"Easy":0,"Medium":0,"Hard":0}
    acc = df[df["status"]=="Accepted"]
    return acc.drop_duplicates(["problem"]).groupby("difficulty")["problem"].nunique().reindex(["Easy","Medium","Hard"], fill_value=0).to_dict()

def tag_counts(df: pd.DataFrame, min_count: int = 1) -> Dict[str, int]:
    if df.empty: return {}
    acc = df[df["status"]=="Accepted"]
    rows = []
    for _, r in acc.iterrows():
        for t in (r["_tags"] or []):
            rows.append(t)
    s = pd.Series(rows, dtype="string")
    counts = s.value_counts()
    counts = counts[counts >= min_count]
    return counts.to_dict()

def acceptance_rate(df: pd.DataFrame) -> float:
    if df.empty: return 0.0
    total = df.shape[0]
    accepted = (df["status"]=="Accepted").sum()
    return accepted/total if total else 0.0

def problems_per_week(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty: return pd.DataFrame(columns=["week","accepted"])
    acc = df[df["status"]=="Accepted"].copy()
    acc["date"] = pd.to_datetime(acc["date"])
    acc["week"] = acc["date"].dt.to_period("W").apply(lambda p: p.start_time.date())
    return acc.groupby("week").size().reset_index(name="accepted").sort_values("week")

def daily_accepted(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty: return pd.DataFrame(columns=["date","accepted"])
    acc = df[df["status"]=="Accepted"].copy()
    acc["date"] = pd.to_datetime(acc["date"]).dt.date
    d = acc.groupby("date").size().reindex(_full_date_index(df), fill_value=0)
    return d.reset_index().rename(columns={"index":"date",0:"accepted"})

def rolling_7_day(df: pd.DataFrame) -> pd.DataFrame:
    daily = daily_accepted(df)
    if daily.empty: return daily
    s = pd.Series(daily["accepted"].values).rolling(7, min_periods=1).sum()
    out = daily.copy()
    out["rolling7"] = s
    return out

def _full_date_index(df: pd.DataFrame) -> pd.DatetimeIndex:
    d = pd.to_datetime(df["date"])
    return pd.date_range(start=d.min(), end=d.max(), freq="D")

def streaks(df: pd.DataFrame) -> Tuple[int, int, pd.DataFrame]:
    """Returns (current_streak, longest_streak, daily_df[date,accepted])"""
    daily = daily_accepted(df)
    if daily.empty: return 0, 0, daily
    daily["has"] = daily["accepted"] > 0
    # longest streak
    longest = curr = 0
    for has in daily["has"]:
        if has:
            curr += 1
            longest = max(longest, curr)
        else:
            curr = 0
    # current streak from end
    curr_streak = 0
    for has in reversed(list(daily["has"])):
        if has: curr_streak += 1
        else: break
    return curr_streak, longest, daily

def weak_tags_suggestions(df: pd.DataFrame, top_k: int = 5) -> List[str]:
    """Suggest tags you struggle with: low acceptance rate on attempted tags."""
    if df.empty: return []
    # Attempted per tag
    attempts = []
    for _, r in df.iterrows():
        for t in (r["_tags"] or []):
            attempts.append((t, r["status"]=="Accepted"))
    if not attempts: return []
    tag_df = pd.DataFrame(attempts, columns=["tag","is_ac"])
    grp = tag_df.groupby("tag").agg(attempts=("is_ac","size"), ac=("is_ac","sum"))
    grp["acc_rate"] = grp["ac"] / grp["attempts"]
    # Filter tags with >=3 attempts
    grp = grp[grp["attempts"]>=3].sort_values(["acc_rate","attempts"], ascending=[True, False])
    return grp.head(top_k).index.tolist()
