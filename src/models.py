# src/models.py
from __future__ import annotations
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime

Status = Literal["Accepted", "Wrong Answer", "Time Limit Exceeded", "Runtime Error", "Compilation Error"]
Difficulty = Literal["Easy", "Medium", "Hard"]
Source = Literal["upload", "graphql"]

class Submission(BaseModel):
    date: date
    problem: str
    status: Status
    difficulty: Difficulty
    tags: List[str] = Field(default_factory=list)
    source: Source = "upload"

    @field_validator("date", mode="before")
    @classmethod
    def parse_date(cls, v):
        if isinstance(v, date):
            return v
        if isinstance(v, (int, float)):
            # epoch seconds (GraphQL calendars) -> date
            return datetime.utcfromtimestamp(int(v)).date()
        return date.fromisoformat(str(v))

    @field_validator("difficulty", mode="before")
    @classmethod
    def norm_diff(cls, v):
        s = str(v).strip().lower()
        if s.startswith("e"): return "Easy"
        if s.startswith("m"): return "Medium"
        if s.startswith("h"): return "Hard"
        raise ValueError("difficulty must be Easy/Medium/Hard")

    @field_validator("status", mode="before")
    @classmethod
    def norm_status(cls, v):
        s = str(v).strip().lower()
        mapping = {
            "ac": "Accepted",
            "accepted": "Accepted",
            "wa": "Wrong Answer",
            "wrong answer": "Wrong Answer",
            "tle": "Time Limit Exceeded",
            "re": "Runtime Error",
            "rte": "Runtime Error",
            "ce": "Compilation Error",
        }
        return mapping.get(s, v if v in {"Accepted","Wrong Answer","Time Limit Exceeded","Runtime Error","Compilation Error"} else "Wrong Answer")

class DailyStats(BaseModel):
    date: date
    submissions: int = 0
    accepted: int = 0

    @property
    def acceptance_rate(self) -> float:
        return (self.accepted / self.submissions) if self.submissions else 0.0
