# app.py
import os
import uuid
from datetime import date
import pandas as pd
import streamlit as st

from src.config import APP_TITLE, FLAGS, DEFAULT_USERNAME, LEETCODE_COOKIE, USAGE_LOG
from src.io_upload import read_csv_or_json
from src.io_leetcode_graphql import fetch_user_stats
from src.metrics import (
    to_dataframe, total_solved_unique, difficulty_counts, tag_counts,
    acceptance_rate, problems_per_week, rolling_7_day, streaks, weak_tags_suggestions
)
from src.charts import calendar_heatmap, bar_by_dict, weekly_trend_line, rolling7_line
from src.storage import save_json

st.set_page_config(page_title=APP_TITLE, layout="wide")

# --- Usage logging (anon) ---
os.makedirs(os.path.dirname(USAGE_LOG), exist_ok=True)
if "anon_id" not in st.session_state:
    st.session_state["anon_id"] = str(uuid.uuid4())
pd.DataFrame([{"ts": pd.Timestamp.utcnow(), "anon_id": st.session_state["anon_id"], "event": "app_open"}]).to_csv(
    USAGE_LOG, mode="a", header=not os.path.exists(USAGE_LOG), index=False
)

st.title("🧩 LeetCode Progress Tracker")
st.caption("Upload your export (no login), or opt-in to GraphQL for your own account. Respect LeetCode ToS.")

# --- Sidebar: Mode & Inputs ---
with st.sidebar:
    st.header("Data Mode")
    mode = st.radio("Choose a mode", ["Upload (CSV/JSON)", "LeetCode GraphQL (advanced)"], index=0)
    st.markdown("---")
    accepted_only = st.checkbox("Accepted only (filters charts/table)", value=False)
    st.markdown("---")
    if FLAGS.ENABLE_GOALS:
        st.subheader("🎯 Goals")
        monthly_goal = st.number_input("Goal: Medium solves this month", min_value=0, max_value=500, value=20, step=5)
        st.caption("Track progress towards a monthly focus goal.")

subs = []

if mode.startswith("Upload"):
    st.subheader("Upload your submissions CSV/JSON")
    st.write("Columns expected (minimum): **date, problem, status, difficulty**. Optional: **tags** separated by `;` or `,`.")
    up = st.file_uploader("Choose file", type=["csv","json"])
    if up is None:
        st.info("Or try the sample file from `/data/sample_submissions.csv`.")
    else:
        subs = read_csv_or_json(up)
else:
    st.warning("⚠️ Use GraphQL only on your own account. Provide your cookie privately. Respect LeetCode ToS.", icon="⚠️")
    username = st.text_input("LeetCode username", value=DEFAULT_USERNAME)
    cookie_input = st.text_input("LEETCODE_SESSION cookie", type="password", value=LEETCODE_COOKIE)
    fetch_btn = st.button("Fetch recent submissions")
    if fetch_btn and username:
        try:
            result = fetch_user_stats(username, cookie_input)
            subs = result["submissions"]
            save_json([username, "graphql_recent"], [s.model_dump() for s in subs])
            st.success(f"Fetched {len(subs)} recent submissions for @{username}.")
        except Exception as e:
            st.error(f"GraphQL fetch failed: {e}")

# If still empty, load sample quietly
if not subs:
    sample_path = os.path.join("data","sample_submissions.csv")
    if os.path.exists(sample_path):
        with open(sample_path, "rb") as f:
            subs = read_csv_or_json(f)

df = to_dataframe(subs)

# --- Filters ---
if not df.empty:
    # Tag universe for filter
    all_tags = sorted({t for row in df["_tags"] for t in (row or [])})
    col1, col2, col3 = st.columns([1,1,2])
    with col1:
        diffs = st.multiselect("Difficulty", ["Easy","Medium","Hard"], default=["Easy","Medium","Hard"])
    with col2:
        tag_sel = st.multiselect("Tags", all_tags, default=[])
    with col3:
        mind, maxd = df["date"].min(), df["date"].max()
        dr = st.date_input("Date range", value=(mind, maxd), min_value=mind, max_value=maxd)

    filt = df.copy()
    if diffs:
        filt = filt[filt["difficulty"].isin(diffs)]
    if tag_sel:
        filt = filt[filt["_tags"].apply(lambda L: any(t in (L or []) for t in tag_sel))]
    if dr:
        start, end = dr if isinstance(dr, tuple) else (dr, dr)
        filt = filt[(filt["date"]>=start) & (filt["date"]<=end)]
    if accepted_only:
        filt = filt[filt["status"]=="Accepted"]
else:
    filt = df

# --- KPIs ---
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Total solved (unique accepted)", total_solved_unique(df))
with c2:
    r7 = rolling_7_day(df)
    last7 = int(r7.tail(1)["rolling7"].iloc[0]) if not r7.empty else 0
    st.metric("Solved (last 7 days)", last7)
with c3:
    cur_streak, long_streak, _ = streaks(df)
    st.metric("Current streak (days)", cur_streak)
with c4:
    st.metric("Acceptance rate", f"{acceptance_rate(df):.0%}")

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Problems Table", "Streaks", "Export & Share"])

with tab1:
    colA, colB = st.columns([2,1])
    with colA:
        cal = calendar_heatmap(rolling_7_day(df)[["date","rolling7"]].rename(columns={"rolling7":"accepted"})
                               if not df.empty else pd.DataFrame(columns=["date","accepted"]))
        st.plotly_chart(cal, use_container_width=True)
    with colB:
        st.plotly_chart(bar_by_dict(difficulty_counts(filt), "Solved by difficulty (unique)", "Difficulty", "Problems"), use_container_width=True)

    colC, colD = st.columns([1,1])
    with colC:
        st.plotly_chart(weekly_trend_line(problems_per_week(filt)), use_container_width=True)
    with colD:
        st.plotly_chart(bar_by_dict(tag_counts(filt, min_count=1), "Solved by tag (accepted)", "Tag", "Problems"), use_container_width=True)

    if FLAGS.ENABLE_SUGGESTIONS and not df.empty:
        weak = weak_tags_suggestions(df, top_k=5)
        if weak:
            st.info("🧠 Suggestions: practice these tags based on your history → " + ", ".join(weak))

    if FLAGS.ENABLE_GOALS and not df.empty:
        # progress for Medium this month
        today = pd.to_datetime(date.today())
        month_start = today.replace(day=1).date()
        mdf = df[(df["difficulty"]=="Medium") & (df["status"]=="Accepted") & (df["date"]>=month_start)]
        done = int(mdf.drop_duplicates(["problem"]).shape[0])
        pct = 0 if monthly_goal==0 else min(1.0, done/monthly_goal)
        st.markdown("### Monthly goal progress (Medium)")
        st.progress(pct, text=f"{done}/{monthly_goal} Medium problems accepted this month")

with tab2:
    st.subheader("Problems")
    if filt.empty:
        st.info("No rows match your filters yet.")
    else:
        show = filt.drop(columns=["_tags"]).copy()
        show["tags"] = show["tags"].apply(lambda L: ", ".join(L or []))
        st.dataframe(show, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("Streaks")
    if df.empty:
        st.info("No data yet.")
    else:
        cur, longest, daily = streaks(df)
        c1, c2 = st.columns(2)
        with c1: st.metric("Current streak", cur)
        with c2: st.metric("Longest streak", longest)
        st.plotly_chart(calendar_heatmap(daily.rename(columns={"accepted":"accepted"}), title="Accepted per day"), use_container_width=True)

with tab4:
    st.subheader("Export filtered table")
    if filt.empty:
        st.info("Nothing to export.")
    else:
        out = filt.drop(columns=["_tags"]).copy()
        out["tags"] = out["tags"].apply(lambda L: ";".join(L or []))
        csv = out.to_csv(index=False).encode("utf-8")
        st.download_button("Download CSV", data=csv, file_name="filtered_submissions.csv", mime="text/csv")
    st.markdown("---")
    st.subheader("Share")
    st.write("Invite classmates to try it: **share your Streamlit app URL** (e.g., Streamlit Community Cloud).")
    st.caption("The app logs anonymous usage events (timestamp + random ID) in `logs/usage.csv` so you can say “used by 50+ peers.”")

st.markdown("---")
st.caption("Privacy-first: default is Upload mode. GraphQL is optional and isolated. Cookies never stored or logged.")
