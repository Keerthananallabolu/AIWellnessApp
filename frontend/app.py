# app.py — Main Home Dashboard
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import streamlit as st
import json
from pathlib import Path
from notify import notify_if_needed


# -----------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------
st.set_page_config(
    page_title="AI Wellness App",
    page_icon="🏠",
    layout="wide"
)

# -----------------------------------------------------
# PATHS
# -----------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
WELLNESS_FILE = ROOT / "wellness_data.json"
SOCIAL_FILE = ROOT / "social_data.json"
CSS_FILE = ROOT / "style.css"

# -----------------------------------------------------
# LOAD CSS
# -----------------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True
    )

# -----------------------------------------------------
# LOAD FILES
# -----------------------------------------------------
def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r") as f:
                return json.load(f)
    except:
        return default
    return default

wellness = load_json(WELLNESS_FILE, {"xp": 0, "streak": 0, "habits": []})
social = load_json(SOCIAL_FILE, {"friends": [], "friend_requests": [], "groups": []})

username = "User"  # Basic username placeholder

# -----------------------------------------------------
# HERO SECTION
# -----------------------------------------------------
st.markdown(
    """
    <div class='hero fade-in' role="banner">
        <h1>🌱 AI Wellness Coach</h1>
        <p>Build habits, earn XP, track streaks, analyze progress, chat with friends, and grow daily!</p>
    </div>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------
# XP + STREAK DISPLAY
# -----------------------------------------------------
xp = wellness.get("xp", 0)
streak = wellness.get("streak", 0)

xp_percent = min(xp % 100, 100)

col1, col2, col3 = st.columns([1, 1, 2])

with col1:
    st.markdown(
        f"""
        <div class="xp-ring" style="--xp:{xp_percent}%;">
            <div class="inner">{xp}%</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.metric("Total XP", xp)

with col2:
    st.metric("Current Streak", f"{streak} days")

# -----------------------------------------------------
# NOTIFICATIONS
# -----------------------------------------------------
notes = notify_if_needed(wellness, username)
if notes:
    st.subheader("🔔 Notifications")
    for msg in notes:
        st.info(msg)

# -----------------------------------------------------
# QUICK ACTION CARDS
# -----------------------------------------------------
st.subheader("📌 Quick Actions")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        """
        <div class="card fade-in">
            <h3>🏋️ Habits</h3>
            <p>Add habits, complete daily tasks, and grow your streak.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        """
        <div class="card fade-in">
            <h3>📊 Analytics</h3>
            <p>Visualize your weekly performance and XP trends.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c3:
    st.markdown(
        """
        <div class="card fade-in">
            <h3>🤖 AI Assistant</h3>
            <p>Generate smart habit plans using AI reasoning.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------------------------------
# FRIENDS / SOCIAL PREVIEW
# -----------------------------------------------------
st.subheader("👥 Social Overview")

friends = [f["friend"] for f in social.get("friends", []) if f["user"] == username]
groups = [g["name"] for g in social.get("groups", []) if username in g["members"]]

colA, colB = st.columns(2)

with colA:
    st.markdown(
        "<div class='card fade-in'><h4>Friends</h4>"
        + (", ".join(friends) if friends else "No friends yet")
        + "</div>",
        unsafe_allow_html=True,
    )

with colB:
    st.markdown(
        "<div class='card fade-in'><h4>Groups</h4>"
        + (", ".join(groups) if groups else "No groups joined")
        + "</div>",
        unsafe_allow_html=True,
    )

# -----------------------------------------------------
# FOOTER
# -----------------------------------------------------
st.markdown(
    "<div style='text-align:center; opacity:0.6; margin-top:40px;'>"
    "AI Wellness App • Powered by Streamlit • With offline AI"
    "</div>",
    unsafe_allow_html=True,
)
