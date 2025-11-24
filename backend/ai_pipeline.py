import os, json
from typing import List, Optional

try:
    import openai
    OPENAI = True
except Exception:
    OPENAI = False

MODEL = "gpt-4o-mini"

FALLBACK = {
    "Sleep Better": [
        "Go to bed 15 minutes earlier on 5 nights this week.",
        "Avoid screens 30 minutes before bed for 5 nights.",
        "Practice a 5-minute breathing exercise nightly."
    ],
    "Be Fit": [
        "Walk 20 minutes at least 5 days this week.",
        "Complete a 10-minute bodyweight routine 3 times this week.",
        "Replace one snack with a healthy option daily."
    ],
    "Study More": [
        "Study focused for 25 minutes using Pomodoro, 5 days this week.",
        "Review notes for 15 minutes after each session.",
        "Do one practice question or flashcard set daily."
    ]
}


def openai_key_present() -> bool:
    return OPENAI and (os.environ.get("OPENAI_API_KEY") or getattr(openai, "api_key", None))


def generate_habits(goal: str, mood: Optional[int] = None, difficulty: str = "Medium") -> List[str]:
    """
    Generate 3 short SMART habits for the given goal.
    Falls back to a static list if OpenAI key is not configured.
    """
    if not openai_key_present():
        return FALLBACK.get(goal, [f"Do a small action for {goal} this week."] * 3)[:3]

    mood_line = f"User mood: {mood}." if mood is not None else ""
    prompt = (
        f"You are a friendly wellness coach. Create exactly 3 SMART weekly habit suggestions "
        f"for the goal: '{goal}'. {mood_line} Difficulty: {difficulty}. "
        "Keep suggestions short (one line each). Return a JSON array of 3 strings."
    )
    try:
        openai.api_key = os.environ.get("OPENAI_API_KEY")
        resp = openai.ChatCompletion.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.6,
        )
        text = resp["choices"][0]["message"]["content"].strip()
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list) and len(parsed) >= 3:
                return parsed[:3]
        except Exception:
            lines = [ln.strip(" -123.)") for ln in text.splitlines() if ln.strip()]
            cleaned = []
            for ln in lines:
                if ln and ln not in cleaned:
                    cleaned.append(ln)
            if len(cleaned) >= 3:
                return cleaned[:3]
    except Exception as e:
        print("OpenAI request failed:", e)

    return FALLBACK.get(goal, [f"Do one small step daily for {goal}."] * 3)[:3]


def generate_weekly_summary(goal: str, habits: list, week_start: str, week_end: str) -> str:
    """
    Generate a weekly summary text based on completed habits.
    Uses OpenAI if available, otherwise a simple deterministic summary.
    """
    if not openai_key_present():
        total_assigned = sum(h.get("total_days_assigned", 5) for h in habits)
        total_completed = sum(len(h.get("completed_days", [])) for h in habits)
        pct = int((total_completed / total_assigned) * 100) if total_assigned else 0
        lines = [
            f"Weekly Summary for {goal} ({week_start} - {week_end}):",
            f"You completed {total_completed} of {total_assigned} actions ({pct}%).",
        ]
        for h in habits:
            lines.append(
                f"- {h['text']} — {len(h.get('completed_days', []))}/{h.get('total_days_assigned', 5)}"
            )
        lines.append("Great job! Keep going next week.")
        return "\n".join(lines)

    prompt = f"Write a friendly concise weekly summary for '{goal}' from {week_start} to {week_end}. Habits:\n"
    for i, h in enumerate(habits):
        prompt += f"{i+1}. {h['text']} — completed {len(h.get('completed_days', []))}/{h.get('total_days_assigned', 5)}\n"
    prompt += "\nInclude compliments and one improvement tip."

    try:
        openai.api_key = os.environ.get("OPENAI_API_KEY")
        resp = openai.ChatCompletion.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
            temperature=0.6,
        )
        return resp["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print("OpenAI summary failed", e)
        # Fallback to deterministic mode
        return generate_weekly_summary(goal, habits, week_start, week_end)
