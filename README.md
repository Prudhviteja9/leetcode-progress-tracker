# README.md

# LeetCode Progress Tracker

Track your LeetCode practice **without scraping**:
- **Upload mode (default):** drag–drop a CSV/JSON export of your submissions.
- **Optional GraphQL mode:** fetch your own recent submissions with your *own* cookie. **Use only for your account and respect LeetCode ToS.**

## Features
- KPIs: total solved (unique), last-7 solves, current & longest streak, acceptance rate
- Filters: date range, difficulty, tags, “Accepted only”
- Charts: calendar heatmap, bar by difficulty & tag, weekly trend, 7-day rolling
- Streaks view
- Export filtered table to CSV
- Anonymous usage log → `logs/usage.csv` (to claim “used by 50+ peers”)
- (Bonus) Monthly goal tracker for Medium problems
- Suggestions: weakest tags to practice

## Quickstart

```bash
git clone <your-repo-url>
cd leetcode-progress-tracker
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
