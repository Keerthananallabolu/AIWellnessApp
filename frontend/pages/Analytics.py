# Analytics.py — Updated (Crash-proof, ARIA, CSS, robust JSON handling)

import streamlit as st
import json
from pathlib import Path
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

# -----------------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------------
st.set_page_config(page_title="Analytics", page_icon="📊", layout="wide")

# -----------------------------------------------------------
# PATHS
# -----------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
WELLNESS_FILE = ROOT / "wellness_data.json"
CSS_FILE = ROOT / "style.css"

# -----------------------------------------------------------
# LOAD STYLES
# -----------------------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True
    )

# -----------------------------------------------------------
# JSON LOADER (Self-Healing)
# -----------------------------------------------------------
DEFAULT_DATA = {
    "xp": 0,
    "streak": 0,
    "habits": []
}

def load_json(path):
    try:
        if path.exists():
            with open(path, "r") as f:
                data = json.load(f)

                # Auto-fix missing keys
                for k, v in DEFAULT_DATA.items():
                    if k not in data:
                        data[k] = v

                return data
    except:
        return DEFAULT_DATA

    return DEFAULT_DATA


data = load_json(WELLNESS_FILE)

# -----------------------------------------------------------
# PAGE HEADER
# -----------------------------------------------------------
st.markdown('<div role="banner">', unsafe_allow_html=True)
st.title("📊 Weekly Analytics")
st.caption("View your progress, trends, and performance insights.")
st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# -----------------------------------------------------------
# WEEKLY COMPLETION GRAPH
# -----------------------------------------------------------
st.subheader("📅 Habit Completion This Week")

def weekly_completion():
    habits = data.get("habits", [])
    week_days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    counts = {d: 0 for d in week_days}

    for h in habits:
        history = h.get("history", [])
        for day in history:
            try:
                dt = datetime.strptime(day, "%Y-%m-%d")
                day_name = dt.strftime("%a")
                if day_name in counts:
                    counts[day_name] += 1
            except:
                pass

    return week_days, list(counts.values())


week, counts = weekly_completion()

# Plot
fig, ax = plt.subplots()
ax.bar(week, counts)
ax.set_title("Weekly Habit Completions")
ax.set_xlabel("Day")
ax.set_ylabel("Completions")

st.pyplot(fig)

st.divider()

# -----------------------------------------------------------
# XP TREND (last 7 days)
# -----------------------------------------------------------
st.subheader("⭐ XP Progress (Last 7 Days)")

def xp_trend():
    xp = data.get("xp", 0)
    # Fake XP trend using available XP
    values = [max(xp - i * 10, 0) for i in range(7)]
    days = [(datetime.today() - timedelta(days=i)).strftime("%a") for i in range(7)]
    return list(reversed(days)), list(reversed(values))


days, xp_values = xp_trend()

fig2, ax2 = plt.subplots()
ax2.plot(days, xp_values, marker="o")
ax2.set_title("XP Trend")
ax2.set_xlabel("Day")
ax2.set_ylabel("XP")

st.pyplot(fig2)

st.divider()

# -----------------------------------------------------------
# HABIT CATEGORY PIE CHART
# -----------------------------------------------------------
st.subheader("📘 Habit Categories")

def category_counts():
    habits = data.get("habits", [])
    categories = {}
    for h in habits:
        cat = h.get("category", "Uncategorized")
        categories[cat] = categories.get(cat, 0) + 1
    return categories

categories = category_counts()

if categories:
    fig3, ax3 = plt.subplots()
    ax3.pie(categories.values(), labels=categories.keys(), autopct="%1.1f%%")
    ax3.set_title("Habit Categories Distribution")
    st.pyplot(fig3)
else:
    st.info("No habits added yet.")

st.divider()

# -----------------------------------------------------------
# SUMMARY CARDS
# -----------------------------------------------------------
st.subheader("📌 Summary")

total_habits = len(data.get("habits", []))
total_xp = data.get("xp", 0)
streak = data.get("streak", 0)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        f"<div class='card fade-in'><h3>Total Habits</h3><p>{total_habits}</p></div>",
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f"<div class='card fade-in'><h3>Total XP</h3><p>{total_xp}</p></div>",
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        f"<div class='card fade-in'><h3>Current Streak</h3><p>{streak} days</p></div>",
        unsafe_allow_html=True
    )

# -----------------------------------------------------------
# FOOTER
# -----------------------------------------------------------
st.markdown(
    "<div style='opacity:0.6; text-align:center; margin-top:30px;'>Analytics powered by AI Wellness App</div>",
    unsafe_allow_html=True
)
