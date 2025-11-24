# AI_Assistant.py — Offline AI Assistant (LangGraph-style simulation)
# Place this file at: frontend/pages/4_AI_Assistant.py

import streamlit as st
import json
import os
import sys
from datetime import datetime
from pathlib import Path
import random

# --------------------------------------------------------
# PAGE CONFIG (first Streamlit command)
# --------------------------------------------------------
st.set_page_config(page_title="AI Assistant", page_icon="🤖", layout="wide")

# --------------------------------------------------------
# Ensure project root is importable (so we can read/write JSON)
# --------------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

# --------------------------------------------------------
# Paths and files
# --------------------------------------------------------
AI_MEMORY_FILE = Path(ROOT) / "ai_memory.json"
CSS_FILE = Path(ROOT) / "style.css"

# --------------------------------------------------------
# Load CSS
# --------------------------------------------------------
if CSS_FILE.exists():
    st.markdown(f"<link rel='stylesheet' href='file://{CSS_FILE}' />", unsafe_allow_html=True)

# --------------------------------------------------------
# JSON helpers
# --------------------------------------------------------
DEFAULT_MEMORY = {"history": []}

def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                # ensure history key exists
                if "history" not in data:
                    data["history"] = []
                return data
    except Exception:
        pass
    # if missing or corrupted, create default
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=2)
    except Exception:
        pass
    return default.copy()

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        st.error(f"Could not save AI memory: {e}")

memory = load_json(AI_MEMORY_FILE, DEFAULT_MEMORY)

# --------------------------------------------------------
# Simulated LangGraph reasoning utilities
# --------------------------------------------------------
def langgraph_trace(goal, user_profile=None, mode="Passive"):
    """
    Return a list of reasoning steps (simulated) that explain why the AI selected the habits.
    This is intentionally transparent and deterministic enough for reproducibility.
    """
    steps = []
    steps.append(f"1) Received goal: '{goal}'")
    # classify
    goal_lower = goal.lower()
    if any(k in goal_lower for k in ["sleep", "bed", "sleeping", "insomnia"]):
        category = "sleep"
    elif any(k in goal_lower for k in ["weight", "lose", "diet", "calorie", "fat"]):
        category = "diet"
    elif any(k in goal_lower for k in ["exercise", "run", "walk", "fitness", "gym"]):
        category = "fitness"
    elif any(k in goal_lower for k in ["focus", "study", "productiv", "concentrat"]):
        category = "focus"
    else:
        category = "general"

    steps.append(f"2) Classified goal as category: {category}")
    steps.append("3) Retrieved templates and constraints for the category")
    steps.append(f"4) Mode selected: {mode} — adjusting difficulty and frequency")
    steps.append("5) Applying LangGraph micro-policy: break goals into small daily habits")
    steps.append("6) Using randomness seed for schedule diversity")
    steps.append("7) Emitting habit suggestions and weekly schedule")
    return steps

def generate_habits_from_goal(goal, mode="Passive"):
    """
    Generate 3-5 habit suggestions based on the goal.
    Mode affects the granularity and assertiveness of suggestions.
    """
    goal_lower = goal.lower()
    templates = {
        "sleep": [
            "Avoid screens 1 hour before bedtime",
            "Go to bed at a fixed time each night",
            "Reduce caffeine after 2PM",
            "Write a 5-minute wind-down journal before bed"
        ],
        "fitness": [
            "Walk briskly for 20 minutes",
            "Do a 10-minute stretch routine in the morning",
            "Perform a bodyweight workout 3x per week",
            "Take the stairs instead of the elevator when possible"
        ],
        "diet": [
            "Drink 1.5–2L of water daily",
            "Add one serving of vegetables to lunch",
            "Replace sugary snacks with fruit",
            "Cook a home-cooked meal 4x per week"
        ],
        "focus": [
            "Use the Pomodoro method (25/5) for 2 sessions daily",
            "Plan the top 3 tasks each morning",
            "Do a 5-minute mindfulness breathing before work",
            "Turn off notifications for focused blocks"
        ],
        "general": [
            "Commit 10 minutes daily to the new routine",
            "Start with the easiest habit first",
            "Track completion in the app every day",
            "Review progress every Sunday evening"
        ]
    }

    # pick category
    if "sleep" in goal_lower:
        pool = templates["sleep"]
    elif any(k in goal_lower for k in ["weight", "diet", "calorie"]):
        pool = templates["diet"]
    elif any(k in goal_lower for k in ["exercise", "run", "walk", "fitness"]):
        pool = templates["fitness"]
    elif any(k in goal_lower for k in ["focus", "study", "concentrat"]):
        pool = templates["focus"]
    else:
        pool = templates["general"]

    # Mode impacts how many habits and how directive they are
    if mode.startswith("Directive"):
        # pick 4 items, slightly more prescriptive
        count = min(4, len(pool))
    else:
        # passive gives 3 suggestions
        count = min(3, len(pool))

    random.seed(goal + mode)  # deterministic per goal+mode
    result = random.sample(pool, count)
    return result

def generate_weekly_schedule(habits, mode="Passive"):
    """
    Create a simple weekly schedule mapping each habit to selected days.
    Directive mode -> more frequent schedule.
    """
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    schedule = {}
    for h in habits:
        if mode.startswith("Directive"):
            freq = random.choice([5, 6])  # 5-6 times/week
        else:
            freq = random.choice([3, 4])  # 3-4 times/week
        schedule[h] = random.sample(days, freq)
    return schedule

# --------------------------------------------------------
# UI: Header and input
# --------------------------------------------------------
st.markdown('<div role="banner" aria-label="AI Assistant Header">', unsafe_allow_html=True)
st.title("🤖 AI Wellness Assistant")
st.caption("Offline AI habit coach with explainability (LangGraph-style trace).")
st.markdown('</div>', unsafe_allow_html=True)

st.divider()

st.markdown('<div role="form" aria-label="AI goal input section">', unsafe_allow_html=True)
goal = st.text_input("What is your wellness goal?", placeholder="e.g., improve sleep, increase steps, reduce sugar...")
mode = st.radio("AI Mode", ["Passive — suggestions", "Directive — step-by-step plan"], horizontal=True)
run = st.button("Generate Plan")
st.markdown('</div>', unsafe_allow_html=True)

# --------------------------------------------------------
# Run generation
# --------------------------------------------------------
if run:
    if not goal.strip():
        st.warning("Please enter a goal for the assistant to generate a plan.")
    else:
        # Generate trace, habits, schedule
        trace = langgraph_trace(goal, mode=mode)
        habits = generate_habits_from_goal(goal, mode=mode)
        schedule = generate_weekly_schedule(habits, mode=mode)

        # Save to memory
        record = {
            "goal": goal,
            "mode": mode,
            "habits": habits,
            "schedule": schedule,
            "trace": trace,
            "time": datetime.now().isoformat()
        }
        memory.setdefault("history", []).append(record)
        save_json(AI_MEMORY_FILE, memory)
        st.success("AI plan generated and saved to history.")
        # Show result below without reload

# --------------------------------------------------------
# Display latest output (if any)
# --------------------------------------------------------
if memory.get("history"):
    last = memory["history"][-1]
    st.markdown("## 📘 Latest AI Plan")
    tab1, tab2, tab3 = st.tabs(["✨ Habit Plan", "📅 Weekly Schedule", "🧠 Explainability"])

    with tab1:
        st.markdown('<div role="list" aria-label="AI generated habits">', unsafe_allow_html=True)
        st.subheader("Generated Habits")
        for h in last.get("habits", []):
            st.markdown(f"<div class='card fade-in' role='article'>{h}</div>", unsafe_allow_html=True)
        if last.get("mode", "").startswith("Directive"):
            st.markdown("""
            <div class='card fade-in'>
            <h4>Step-by-step guidance</h4>
            <ol>
                <li>Pick the easiest habit and commit for 7 days.</li>
                <li>When consistent, add the second habit.</li>
                <li>Review each Sunday and adjust schedule.</li>
            </ol>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.subheader("Weekly Schedule")
        st.markdown('<div role="table" aria-label="AI schedule">', unsafe_allow_html=True)
        for habit, days in last.get("schedule", {}).items():
            st.markdown(f"<div class='card fade-in'><b>{habit}</b><br><span style='opacity:0.8;'>Days: {', '.join(days)}</span></div>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.subheader("Explainability — LangGraph Trace")
        st.markdown('<div role="list" aria-label="AI reasoning trace">', unsafe_allow_html=True)
        for step in last.get("trace", []):
            st.markdown(f"<div class='trace-box'>{step}</div>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No AI history yet — generate a plan to see it here.")

st.divider()

# --------------------------------------------------------
# Full history (expanders)
# --------------------------------------------------------
st.subheader("🗂 AI Plan History")
if not memory.get("history"):
    st.info("No history yet.")
else:
    for item in reversed(memory["history"]):
        t = item.get("time", "")[:19]
        with st.expander(f"Goal: {item.get('goal','(no goal)')} — {t}"):
            st.markdown("**Habits**")
            for h in item.get("habits", []):
                st.markdown(f"- {h}")
            st.markdown("**Schedule**")
            for habit, days in item.get("schedule", {}).items():
                st.markdown(f"- **{habit}**: {', '.join(days)}")
            st.markdown("**Trace**")
            for s in item.get("trace", []):
                st.markdown(f"- {s}")

# --------------------------------------------------------
# Utilities: export / clear
# --------------------------------------------------------
st.divider()
st.markdown('<div role="region" aria-label="AI data controls">', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    if st.button("Export AI History", key="export_ai"):
        st.download_button("Download ai_memory.json", data=json.dumps(memory, indent=2), file_name="ai_memory.json")
with col2:
    if st.button("Clear AI History", key="clear_ai"):
        memory["history"] = []
        save_json(AI_MEMORY_FILE, memory)
        st.warning("AI history cleared.")
        st.experimental_rerun()
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div style='opacity:0.7; margin-top:12px;'>AI Assistant (offline) — transparent, safe, and explainable.</div>", unsafe_allow_html=True)
