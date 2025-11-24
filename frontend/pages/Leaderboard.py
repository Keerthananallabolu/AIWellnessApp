# Leaderboard.py — XP ranking leaderboard (Streamlit 1.26 compatible)
import streamlit as st
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# ------------------------------------------------------
# PAGE CONFIG (must be first Streamlit command)
# ------------------------------------------------------
st.set_page_config(page_title="Leaderboard", page_icon="🏆", layout="wide")

# ------------------------------------------------------
# FIX PATH (root folder)
# ------------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

WELLNESS_FILE = Path(ROOT) / "wellness_data.json"
SOCIAL_FILE = Path(ROOT) / "social_data.json"
CSS_FILE = Path(ROOT) / "style.css"
LEADERBOARD_FILE = Path(ROOT) / "leaderboard.json"

# ------------------------------------------------------
# LOAD CSS
# ------------------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True,
    )

# ------------------------------------------------------
# SAFE JSON LOADERS
# ------------------------------------------------------
DEFAULT_WELLNESS = {"username": "", "xp": 0, "streak": 0, "habits": []}
DEFAULT_SOCIAL = {"friends": [], "friend_requests": [], "groups": []}
DEFAULT_LEADERBOARD = {"users": []}

def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in default.items():
                    if k not in data:
                        data[k] = v
                return data
    except:
        pass
    return default.copy()

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        st.error(f"Error saving data: {e}")

wellness = load_json(WELLNESS_FILE, DEFAULT_WELLNESS)
social = load_json(SOCIAL_FILE, DEFAULT_SOCIAL)
leaderboard = load_json(LEADERBOARD_FILE, DEFAULT_LEADERBOARD)

# ------------------------------------------------------
# PAGE HEADER
# ------------------------------------------------------
st.markdown(
    """
    <div class="hero fade-in" role="banner" aria-label="Leaderboard Header">
        <h1>🏆 Leaderboard</h1>
        <p>Compete with friends and climb the XP rankings!</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ------------------------------------------------------
# USERNAME CHECK
# ------------------------------------------------------
username = wellness.get("username", "")

if not username:
    username = st.text_input("Enter your display name", placeholder="Your Name")
    if not username.strip():
        st.warning("Enter your name to appear on the leaderboard.")
        st.stop()

# ------------------------------------------------------
# SAVE USER PROGRESS TO LEADERBOARD
# ------------------------------------------------------
user_entry = next((u for u in leaderboard["users"] if u["name"] == username), None)

if user_entry:
    user_entry["xp"] = wellness.get("xp", 0)
    user_entry["streak"] = wellness.get("streak", 0)
else:
    leaderboard["users"].append({
        "name": username,
        "xp": wellness.get("xp", 0),
        "streak": wellness.get("streak", 0)
    })

save_json(LEADERBOARD_FILE, leaderboard)

# ------------------------------------------------------
# FILTER OPTIONS (Friends Only / Global)
# ------------------------------------------------------
st.subheader("📌 Select Leaderboard Type")

mode = st.radio(
    "Choose leaderboard",
    ["Global Leaderboard", "Friends Only"],
    horizontal=True
)

# ------------------------------------------------------
# GET SCORES
# ------------------------------------------------------
users = leaderboard["users"]

if mode == "Friends Only":
    friends = social.get("friends", [])
    users = [u for u in users if u["name"] in friends or u["name"] == username]

# Sort by XP descending
users = sorted(users, key=lambda x: x["xp"], reverse=True)

# ------------------------------------------------------
# DISPLAY LEADERBOARD
# ------------------------------------------------------
st.subheader("🏅 Rankings")

if not users:
    st.info("No users available yet.")
else:
    rank = 1
    for u in users:
        highlight = "background: #dff0ff;" if u["name"] == username else ""

        st.markdown(
            f"""
            <div class="card fade-in" style="{highlight}">
                <h4>#{rank} — {u['name']}</h4>
                <p>XP: <strong>{u['xp']}</strong> | Streak: {u['streak']} days</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        rank += 1

# ------------------------------------------------------
# AUTO-REFRESH (every 10 seconds)
# ------------------------------------------------------
REFRESH_MS = 10000  # 10 seconds

st.markdown(
    f"""
    <script>
    if (!window.__streamlit_lb_refresh_set) {{
        window.__streamlit_lb_refresh_set = true;
        setTimeout(function() {{
            window.location.reload();
        }}, {REFRESH_MS});
    }}
    </script>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------
# FOOTER
# ------------------------------------------------------
st.markdown(
    "<div style='text-align:center; opacity:0.6; margin-top:20px;'>Leaderboard powered by AIWellnessApp</div>",
    unsafe_allow_html=True,
)
