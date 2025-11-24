# Settings.py — Fully Updated for Streamlit 1.26 (NO set_page_config errors)
import streamlit as st
import json
import os
from pathlib import Path

# ----------------------------------------------------
# MUST BE FIRST STREAMLIT COMMAND
# ----------------------------------------------------
st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

# ----------------------------------------------------
# PATH FIX (to import from project root)
# ----------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_FILE = Path(ROOT) / "wellness_data.json"
SOCIAL_FILE = Path(ROOT) / "social_data.json"
CSS_FILE = Path(ROOT) / "style.css"

if ROOT not in os.sys.path:
    os.sys.path.append(ROOT)

# ----------------------------------------------------
# LOAD CSS
# ----------------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True
    )

# ----------------------------------------------------
# JSON HELPERS
# ----------------------------------------------------
DEFAULT_WELLNESS = {"xp": 0, "streak": 0, "habits": [], "last_done": None}
DEFAULT_SOCIAL = {"friends": [], "friend_requests": [], "groups": []}

def load_json(path, default_data):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k, v in default_data.items():
                    if k not in data:
                        data[k] = v
                return data
    except:
        pass
    return default_data.copy()

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        st.error(f"Error saving data: {e}")

# Load data
wellness = load_json(DATA_FILE, DEFAULT_WELLNESS)
social = load_json(SOCIAL_FILE, DEFAULT_SOCIAL)

# ----------------------------------------------------
# PAGE HEADER
# ----------------------------------------------------
st.markdown(
    """
    <div class='hero fade-in' role="banner" aria-label="Settings Page Header">
        <h1>⚙️ Settings</h1>
        <p>Manage your profile, data, preferences, and app theme.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ----------------------------------------------------
# PROFILE SETTINGS
# ----------------------------------------------------
st.subheader("👤 Profile Settings")

username = st.text_input(
    "Display Name",
    placeholder="Enter your name",
    value=wellness.get("username", ""),
    key="settings_username",
    help="Used for personalization, streaks, and social features."
)

if st.button("Save Name", key="save_name_btn"):
    wellness["username"] = username
    save_json(DATA_FILE, wellness)
    st.success("Display name updated!")

st.divider()

# ----------------------------------------------------
# THEME SETTINGS
# ----------------------------------------------------
st.subheader("🎨 Theme & Appearance")

theme_choice = st.radio(
    "Choose Theme",
    ["Light", "Dark", "System"],
    horizontal=True,
    key="theme_choice",
)

st.info("Theme changes will be applied automatically by Streamlit.")

st.divider()

# ----------------------------------------------------
# DATA MANAGEMENT
# ----------------------------------------------------
st.subheader("🗂 Data Controls")

colA, colB = st.columns(2)

with colA:
    if st.button("💾 Save All Data", key="save_all_btn"):
        save_json(DATA_FILE, wellness)
        save_json(SOCIAL_FILE, social)
        st.success("All data saved!")

with colB:
    if st.button("📤 Export wellness_data.json", key="export_data_btn"):
        st.download_button(
            "Download JSON",
            data=json.dumps(wellness, indent=2),
            file_name="wellness_data.json"
        )

# ----------------------------------------------------
# HARD RESET SECTION
# ----------------------------------------------------
st.divider()
st.subheader("🧨 Danger Zone")

st.warning("⚠ Resetting will delete XP, habits, streaks, friends, and history.")

if st.button("RESET APP (Delete Everything)", key="hard_reset_btn"):
    save_json(DATA_FILE, DEFAULT_WELLNESS)
    save_json(SOCIAL_FILE, DEFAULT_SOCIAL)
    st.error("All data cleared! Restart the app.")
    st.stop()

# ----------------------------------------------------
# FOOTER
# ----------------------------------------------------
st.markdown(
    "<div style='text-align:center; opacity:0.6; margin-top:40px;'>Settings powered by AIWellnessApp ⚙️</div>",
    unsafe_allow_html=True
)
