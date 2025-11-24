# Home.py — Updated (No experimental_autorefresh, JS refresh, XP ring, notifications)
import streamlit as st
import json
from pathlib import Path
from datetime import datetime
import os
import sys
# Initial setup for Issue 2 - Home UI improvements
# -----------------------------------------------------
# FIX IMPORT PATH (allows import from project root)
# -----------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

# -----------------------------------------------------
# IMPORT NOTIFY
# -----------------------------------------------------
try:
    from notify import notify_if_needed
    NOTIFY_OK = True
except Exception:
    NOTIFY_OK = False

# -----------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------
st.set_page_config(page_title="Home", page_icon="💙", layout="wide")

# -----------------------------------------------------
# PATHS
# -----------------------------------------------------
DATA_FILE = Path(ROOT) / "wellness_data.json"
CSS_FILE = Path(ROOT) / "style.css"

# -----------------------------------------------------
# LOAD CSS
# -----------------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True,
    )

# -----------------------------------------------------
# LOAD JSON SAFELY
# -----------------------------------------------------
DEFAULT = {"xp": 0, "streak": 0, "habits": [], "last_done": None}

def load_json():
    try:
        if DATA_FILE.exists():
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                for k, v in DEFAULT.items():
                    if k not in data:
                        data[k] = v
                return data
    except:
        pass
    return DEFAULT.copy()

data = load_json()

# -----------------------------------------------------
# HEADER
# -----------------------------------------------------
st.markdown(
    """
    <div class="hero fade-in" role="banner" aria-label="Home Hero Section">
        <h1>💙AI Wellness Habit Coach - Updated UI Test"</h1>
        <p>Personalized habit coaching — earn XP, build streaks, and get AI suggestions.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------
# USERNAME
# -----------------------------------------------------
st.subheader("Your display name")
username = st.text_input(
    "Enter your name (required for notifications)",
    placeholder="e.g., Abhilash",
    key="username_input",
    label_visibility="collapsed"
)

st.divider()

# -----------------------------------------------------
# XP + STREAK DISPLAY
# -----------------------------------------------------
xp = data.get("xp", 0)
streak = data.get("streak", 0)
xp_percent = min(xp % 100, 100)

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown(
        f"""
        <div class="xp-ring" style="--xp:{xp_percent}%;" aria-label="XP Progress Graphic">
            <div class="inner">{xp}%</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.metric("Total XP Earned", xp)

with col2:
    st.metric("Current Streak", f"{streak} days")

# -----------------------------------------------------
# NOTIFICATIONS
# -----------------------------------------------------
if username.strip() and NOTIFY_OK:
    try:
        notes = notify_if_needed(data, username)
        if notes:
            st.subheader("🔔 Notifications")
            for msg in notes:
                st.info(msg)
    except:
        st.warning("Notifications failed to load.")

# -----------------------------------------------------
# QUICK ACTION CARDS
# -----------------------------------------------------
st.subheader("What would you like to explore?")

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        """
        <div class="card fade-in" role="button" aria-label="Go to Habits Page">
            <h3>🔥 Habits</h3>
            <p>Add habits, complete daily tasks, and earn XP.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c2:
    st.markdown(
        """
        <div class="card fade-in" role="button" aria-label="Go to Analytics Page">
            <h3>📊 Analytics</h3>
            <p>Track your weekly XP, streaks, and performance charts.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with c3:
    st.markdown(
        """
        <div class="card fade-in" role="button" aria-label="Go to AI Assistant Page">
            <h3>🤖 AI Assistant</h3>
            <p>Generate personalized habits and weekly plans.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------------------------------
# SOCIAL PREVIEW
# -----------------------------------------------------
st.subheader("👥 Social Overview")

social_file = Path(ROOT) / "social_data.json"
if social_file.exists():
    try:
        with open(social_file, "r") as f:
            social = json.load(f)
    except:
        social = {}
else:
    social = {}

friends = [f["friend"] for f in social.get("friends", [])]
groups = [g["name"] for g in social.get("groups", [])]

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
        + (", ".join(groups) if groups else "No groups yet")
        + "</div>",
        unsafe_allow_html=True,
    )

# -----------------------------------------------------
# AUTO-REFRESH (JavaScript, works on ALL Streamlit versions)
# -----------------------------------------------------
REFRESH_MS = 10 * 60 * 1000  # 10 minutes

st.markdown(
    f"""
    <script>
    if (!window.__streamlit_home_refresh_set) {{
        window.__streamlit_home_refresh_set = true;
        setTimeout(function() {{
            window.location.reload();
        }}, {REFRESH_MS});
    }}
    </script>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------
# FOOTER
# -----------------------------------------------------
st.markdown(
    "<div style='text-align:center; opacity:0.6; margin-top:40px;'>"
    "AI Wellness App • Home Dashboard"
    "</div>",
    unsafe_allow_html=True,
)
