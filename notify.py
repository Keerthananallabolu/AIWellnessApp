# notify.py — Offline Push Notification Engine
import datetime

# ---------------------------------------------------
# OFFLINE NOTIFICATION RULES
# ---------------------------------------------------
# This file creates *simulated* push notifications.
#
# It is called from:
#   - Home.py
#   - Habits.py
#
# The goal:
#   • Remind user to complete daily habits
#   • Warn if streak is about to break
#   • Celebrate streak milestones
#   • Provide motivational nudges
#
# This works offline — no API needed.
# ---------------------------------------------------


def notify_if_needed(data, username="User"):
    """
    Generates a notification *string* based on current habit + streak state.
    Each calling page can decide how to display it (e.g., st.info).
    """

    # Collect all messages for today
    messages = []

    today = datetime.date.today().isoformat()

    habits = data.get("habits", [])
    streak = data.get("streak", 0)
    last_done = data.get("last_done", None)

    # ---------------------------------------------------
    # 1) If user has *habits* but did not complete any today
    # ---------------------------------------------------
    completed_today = False
    for h in habits:
        if today in h.get("history", []):
            completed_today = True
            break

    if habits and not completed_today:
        messages.append(f"🔔 Hey {username}, don't forget your habits for today!")

    # ---------------------------------------------------
    # 2) Streak warning (did not complete anything today)
    # ---------------------------------------------------
    if streak >= 2 and not completed_today:
        messages.append(
            f"⚠️ Your {streak}-day streak is at risk — finish any habit to keep it alive!"
        )

    # ---------------------------------------------------
    # 3) Streak milestone celebration
    # ---------------------------------------------------
    if completed_today and streak in (3, 5, 7, 14, 21, 30):
        messages.append(
            f"🎉 Congrats {username}! You've reached a **{streak}-day streak** milestone!"
        )

    # ---------------------------------------------------
    # 4) If user completed habits today — positive reinforcement
    # ---------------------------------------------------
    if completed_today:
        messages.append("💙 Great job completing today's habits! Keep it going!")

    # ---------------------------------------------------
    # Format the final result
    # ---------------------------------------------------
    # We return a *list* of messages.
    return messages
