# Habits.py — Fully updated (ARIA, safe JSON, XP/Streak logic, notifications, JS-based auto-refresh)
import streamlit as st
import json
import os
import time
from datetime import date, timedelta
from pathlib import Path

# Page config
st.set_page_config(page_title="Habits", page_icon="🔥", layout="wide")

# Paths
ROOT = Path(__file__).resolve().parents[2]  # AIWellnessApp/
DATA_FILE = ROOT / "wellness_data.json"
CSS_FILE = ROOT / "style.css"

# Load CSS if present
if CSS_FILE.exists():
    st.markdown(f"<link rel='stylesheet' href='file://{CSS_FILE}' />", unsafe_allow_html=True)

# -------------------------
# JSON helpers (robust)
# -------------------------
DEFAULT_DATA = {"habits": [], "xp": 0, "streak": 0, "last_done": None}

def load_json(path):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
                # ensure required keys exist
                for k, v in DEFAULT_DATA.items():
                    if k not in d:
                        d[k] = v
                return d
    except Exception:
        pass
    # If file missing or corrupted, return default and create file
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_DATA, f, indent=2)
    except Exception:
        pass
    return DEFAULT_DATA.copy()

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        st.error(f"Error saving data: {e}")

# Load data
data = load_json(DATA_FILE)

# Try to import notifications helper from project root (notify.py)
# notify_if_needed returns a list of messages to show
try:
    # ensure root is in sys.path (sometimes necessary when streamlit changes cwd)
    import sys, os as _os
    root_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    if root_path not in sys.path:
        sys.path.append(root_path)
    from notify import notify_if_needed
    NOTIFY_AVAILABLE = True
except Exception:
    NOTIFY_AVAILABLE = False

# -------------------------
# Header + accessibility
# -------------------------
st.markdown('<div role="banner" aria-label="Habits Tracking Page Header">', unsafe_allow_html=True)
st.title("🔥 Your Habits")
st.caption("Track habits, earn XP, and build streaks.")
st.markdown("</div>", unsafe_allow_html=True)

st.divider()

# -------------------------
# Username input (for notifications & social)
# -------------------------
st.markdown('<div role="form" aria-label="User identity form">', unsafe_allow_html=True)
username = st.text_input("Your Name", placeholder="Enter your name for streak tracking", label_visibility="visible")
st.markdown("</div>", unsafe_allow_html=True)

# Show notifications (if any)
if username.strip() and NOTIFY_AVAILABLE:
    try:
        notes = notify_if_needed(data, username=username)
        for msg in notes:
            st.info(msg)
    except Exception:
        # don't let notification errors break the page
        pass

# -------------------------
# Add new habit
# -------------------------
st.markdown('<div role="region" aria-label="Add new habit form">', unsafe_allow_html=True)
st.subheader("➕ Add a New Habit")

colA, colB = st.columns([3, 1])
with colA:
    new_habit = st.text_input("Habit Name", placeholder="e.g., Drink water", key="new_habit_name")

with colB:
    add = st.button("Add Habit", key="add_habit_btn")

if add:
    name = (new_habit or "").strip()
    if not name:
        st.warning("Please enter a habit name before adding.")
    else:
        # prevent duplicates by name
        existing = [h["name"] for h in data.get("habits", [])]
        if name in existing:
            st.warning("Habit with this name already exists.")
        else:
            data.setdefault("habits", []).append({
                "name": name,
                "frequency": "Daily",
                "history": []
            })
            save_json(DATA_FILE, data)
            st.success(f"Added habit: {name}")
            # refresh to show new habit immediately
            st.experimental_rerun()

st.markdown("</div>", unsafe_allow_html=True)
st.divider()

# -------------------------
# XP & Streak helpers
# -------------------------
def add_xp(amount):
    data["xp"] = int(data.get("xp", 0)) + int(amount)

def update_streak_on_completion():
    today_str = date.today().isoformat()
    last = data.get("last_done")
    if last == today_str:
        return  # already updated today
    # if last was yesterday, continue streak, else reset to 1
    try:
        if last == (date.today() - timedelta(days=1)).isoformat():
            data["streak"] = int(data.get("streak", 0)) + 1
        else:
            data["streak"] = 1
    except Exception:
        data["streak"] = 1
    data["last_done"] = today_str

# -------------------------
# Habit list UI
# -------------------------
st.markdown('<div role="list" aria-label="List of user habits">', unsafe_allow_html=True)

habits = data.get("habits", [])
if not habits:
    st.info("No habits added yet. Add one above to get started.")
else:
    # iterate with index to ensure unique keys
    for idx, habit in enumerate(habits):
        habit_name = habit.get("name", f"Habit {idx+1}")
        st.markdown(
            f"""
            <div class="card fade-in" role="article" aria-label="Habit card for {habit_name}">
                <h3 style="margin-bottom:6px;">{habit_name}</h3>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Checkbox key must be stable between reruns
        cb_key = f"habit_done_{idx}_{habit_name}"
        done_today = st.checkbox("Done today?", key=cb_key, help=f"Mark {habit_name} as completed today")

        if done_today:
            today = date.today().isoformat()
            if today not in habit.get("history", []):
                # record completion
                habit.setdefault("history", []).append(today)
                add_xp(10)                    # award XP per completion (simple rule)
                update_streak_on_completion() # update streak once per day when first completion occurs
                save_json(DATA_FILE, data)
                st.success(f"✔ Recorded completion for '{habit_name}' (+10 XP)")
                # rerun to update UI metrics and prevent double-add when checkbox persists
                st.experimental_rerun()

        # show recent history (last 7 entries)
        hist = habit.get("history", [])[-7:]
        if hist:
            st.caption(f"Recent: {', '.join(hist)}")
        else:
            st.caption("No history yet")

st.markdown("</div>", unsafe_allow_html=True)
st.divider()

# -------------------------
# XP + Streak summary
# -------------------------
st.markdown('<div role="contentinfo" aria-label="XP and streak summary">', unsafe_allow_html=True)
colX, colY = st.columns(2)
with colX:
    st.metric("🏆 XP", data.get("xp", 0))
with colY:
    st.metric("🔥 Streak (days)", data.get("streak", 0))
st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Save button (explicit) & export
# -------------------------
st.divider()
st.markdown('<div role="region" aria-label="Data management controls">', unsafe_allow_html=True)
c1, c2 = st.columns([1, 1])
with c1:
    if st.button("Save Now", key="save_now_btn"):
        save_json(DATA_FILE, data)
        st.success("Data saved.")
with c2:
    if st.button("Export JSON", key="export_json_btn"):
        st.download_button("Download wellness_data.json", data=json.dumps(data, indent=2), file_name="wellness_data.json")
st.markdown("</div>", unsafe_allow_html=True)

# -------------------------
# Lightweight JS-based auto-refresh (works across Streamlit versions)
# -------------------------
# This reloads the page every 10 minutes to allow notifications and shared-state updates.
REFRESH_MS = 10 * 60 * 1000  # 10 minutes in milliseconds
# Insert a one-liner script — Streamlit won't block this, and it works in browser demo environments.
st.markdown(
    f"""<script>
    // Only set timeout once per page load to avoid stacking timers on full reruns
    if (!window.__streamlit_habits_refresh_set) {{
        window.__streamlit_habits_refresh_set = true;
        setTimeout(function(){{ window.location.reload(); }}, {REFRESH_MS});
    }}
    </script>""",
    unsafe_allow_html=True,
)

# -------------------------
# Small footer
# -------------------------
st.markdown("<div style='opacity:0.7; margin-top:8px;'>Made with ❤️ — AIWellnessApp</div>", unsafe_allow_html=True)
