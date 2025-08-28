# src/io_leetcode_graphql.py
"""
Optional LeetCode GraphQL fetcher (no scraping / no HTML parsing).

⚠️ ToS / Ethics:
- Use ONLY for your own account and with your own cookie.
- Respect LeetCode Terms of Service and rate limits.
- Do NOT hardcode or share cookies. Provide via `.env` or Streamlit input.

This module queries the official GraphQL endpoint:
    https://leetcode.com/graphql
We only fetch a small slice: recent submissions + problem stats.
"""
from __future__ import annotations
import requests
from typing import List, Dict, Any
from .models import Submission

GQL_ENDPOINT = "https://leetcode.com/graphql"

GQL_RECENT = """
query recentSubmissions($username: String!) {
  recentSubmissionList(username: $username) {
    title
    statusDisplay
    lang
    timestamp
  }
}
"""

GQL_PROGRESS = """
query progress($username: String!) {
  allQuestionsCount { difficulty count }
  matchedUser(username: $username) {
    submitStatsGlobal {
      acSubmissionNum { difficulty count }
    }
  }
}
"""

def _headers(cookie: str) -> Dict[str, str]:
    return {
        "Content-Type": "application/json",
        "Referer": "https://leetcode.com/",
        "Origin": "https://leetcode.com",
        "Cookie": cookie,
        "User-Agent": "LeetCodeProgressTracker/1.0",
    }

def fetch_user_stats(username: str, cookie: str) -> dict:
    """Fetch recent submissions + totals via GraphQL. Returns dict with keys:
       submissions: List[Submission]
       totals: dict
    """
    if not cookie:
        raise ValueError("Cookie required. Put in .env or pass in UI.")

    s = requests.Session()
    r1 = s.post(GQL_ENDPOINT, json={"query": GQL_RECENT, "variables": {"username": username}}, headers=_headers(cookie), timeout=15)
    r1.raise_for_status()
    recent = (r1.json().get("data") or {}).get("recentSubmissionList") or []

    # Map recent to Submission; difficulty is unknown from this query → set as Medium (neutral) unless you have a mapping
    # (Keeping it simple & safe. Users should prefer Upload mode for precise difficulties.)
    submissions: List[Submission] = []
    for item in recent:
        submissions.append(Submission(
            date=int(item["timestamp"]),
            problem=item["title"],
            status=item["statusDisplay"],
            difficulty="Medium",  # conservative default
            tags=[],
            source="graphql",
        ))

    r2 = s.post(GQL_ENDPOINT, json={"query": GQL_PROGRESS, "variables": {"username": username}}, headers=_headers(cookie), timeout=15)
    r2.raise_for_status()
    prog = (r2.json().get("data") or {})

    return {"submissions": submissions, "totals": prog}
