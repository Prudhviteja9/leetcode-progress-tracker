# 🟢 LeetCode Progress Tracker

A simple yet powerful dashboard to track your **LeetCode practice journey** 📊.  
Upload your submissions or connect via LeetCode’s GraphQL (optional) and visualize your progress with charts, streaks, and goals.

---

## ✨ Features
- 📂 **Upload Mode (Default)** → Upload a CSV/JSON export of your submissions  
  *(columns: `date, problem, status, difficulty, tags(optional)`)*  
- 🔒 **GraphQL Mode (Optional)** → Fetch data via LeetCode API using your own cookie (`.env`)  
  *(shows a warning to respect ToS)*  
- 📊 **Charts & KPIs**
  - Calendar heatmap (solves per day)  
  - Weekly trend line  
  - Bar charts by difficulty & tags  
  - KPI cards: total solved, streaks, acceptance rate  
- 🏆 **Goals** → e.g., *Solve 20 Medium problems this month* with progress bar  
- 🔄 **Export & Share** → Download filtered problems as CSV  
- 🧾 **Usage Counter** → Track “used by 50+ peers” via simple logs  

---

## 📸 Screenshots
### Overview
![overview](docs/screenshot_overview.png)

### Streaks
![streaks](docs/screenshot_streaks.png)

---

## 🚀 Getting Started

### 1️⃣ Clone the repo
```bash
git clone https://github.com/Prudhviteja9/leetcode-progress-tracker.git
cd leetcode-progress-tracker
2️⃣ Create virtual environment
bash
Copy code
python -m venv .venv
.\.venv\Scripts\activate   # (Windows)
source .venv/bin/activate  # (Mac/Linux)
3️⃣ Install dependencies
bash
Copy code
pip install -r requirements.txt
4️⃣ Run the app
bash
Copy code
streamlit run app.py
Now open 👉 http://localhost:8501

📂 Data Formats
Example CSV
csv
Copy code
date,problem,status,difficulty,tags
2025-07-01,Two Sum,Accepted,Easy,Array;Hash Table
2025-07-02,Valid Anagram,Wrong Answer,Easy,Hash Table;String
2025-07-03,Best Time to Buy and Sell Stock,Accepted,Easy,Array;DP
date → YYYY-MM-DD

status → Accepted or other verdicts

difficulty → Easy | Medium | Hard

tags → optional (; or , separated)

🔐 Optional GraphQL Mode
Copy .env.sample → .env

Add your cookie:

env
Copy code
LEETCODE_COOKIE=your_leetcode_cookie_here
DEFAULT_USERNAME=your_username
Select GraphQL Mode in sidebar.

⚠️ Important: Only use on your own account. Respect LeetCode ToS.

🌐 Deploy on Streamlit Cloud
Push this repo to GitHub.

Go to Streamlit Cloud.

Create a new app → select repo → branch main → main file app.py.

Set runtime.txt to pin Python (e.g., python-3.11).

(Optional) Add .env secrets in App Settings → Secrets.

Live demo: leetcode-progress-tracker-prudhvi.streamlit.app

📦 Project Structure
bash
Copy code
leetcode-progress-tracker/
│── app.py                # Main Streamlit app
│── requirements.txt      # Dependencies
│── runtime.txt           # Python version (for Streamlit Cloud)
│── .gitignore
│── .env.sample
│── LICENSE
│── README.md
│── data/
│    └── sample_submissions.csv
│── src/
│    ├── config.py
│    ├── models.py
│    ├── io_upload.py
│    ├── io_leetcode_graphql.py
│    ├── metrics.py
│    ├── charts.py
│    └── storage.py
📜 License
MIT License © 2025 Prudhvi Teja

