# src/io_upload.py
from __future__ import annotations
import pandas as pd
from typing import List
from .models import Submission

CANON_COLS = {
    "date": ["date", "submission_date", "submitted_at"],
    "problem": ["problem", "title", "question", "problem_name"],
    "status": ["status", "result", "verdict"],
    "difficulty": ["difficulty", "level"],
    "tags": ["tags", "topic_tags", "topics"],
}

def _find_col(df: pd.DataFrame, keys: list[str]) -> str | None:
    cols = {c.lower(): c for c in df.columns}
    for k in keys:
        if k in cols:
            return cols[k]
    return None

def _normalize_df(df: pd.DataFrame) -> pd.DataFrame:
    # Build a column map; if a canonical column is missing, create an empty column of correct length
    pieces = {}
    n = len(df)
    for canon, alts in CANON_COLS.items():
        src = _find_col(df, alts)
        if src is not None:
            pieces[canon] = df[src]
        else:
            # create an empty series with correct length
            pieces[canon] = pd.Series([None] * n)

    out = pd.DataFrame(pieces)

    # Normalize tags -> list[str]
    out["tags"] = (
        out["tags"]
        .fillna("")
        .astype(str)
        .apply(lambda s: [t.strip() for t in s.replace("|", ";").replace(",", ";").split(";") if t.strip()])
    )

    return out

def read_csv_or_json(file) -> List[Submission]:
    """Reads a CSV/JSON file-like and returns a list[Submission]."""
    name = getattr(file, "name", "")
    if name.endswith(".json"):
        df = pd.read_json(file)
    else:
        df = pd.read_csv(file)

    # If the JSON is a single dict (not a list), wrap it
    if isinstance(df, dict):
        df = pd.DataFrame([df])

    df = _normalize_df(df)
    records = []
    for row in df.to_dict(orient="records"):
        try:
            records.append(Submission(**row, source="upload"))
        except Exception:
            # skip bad rows silently; you can add logging if you prefer
            continue
    return records
