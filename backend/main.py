from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import datetime, uuid

import backend.storage as storage
import backend.ai_pipeline as ai

app = FastAPI(title="Wellness Backend API")


def ensure_user_exists(state, username: str):
    users = state.setdefault("users", {})
    if username not in users:
        users[username] = {
            "profile": {"name": username, "joined": datetime.datetime.utcnow().isoformat()},
            "goal": None,
            "difficulty": "Medium",
            "mood": 7,
            "habits": [],
            "friends": [],
            "groups": [],
            "assigned_to_me": [],
            "xp": 0,
            "streak": 0,
            "last_complete_date": None,
        }


class GenerateRequest(BaseModel):
    username: str
    goal: str
    mood: Optional[int] = None
    difficulty: str = "Medium"


@app.post("/generate_habits")
def generate_habits(req: GenerateRequest):
    state = storage.get_state()
    ensure_user_exists(state, req.username)
    texts = ai.generate_habits(req.goal, mood=req.mood, difficulty=req.difficulty)
    now = datetime.datetime.utcnow().isoformat()
    habits = []
    for t in texts:
        habits.append(
            {
                "id": str(uuid.uuid4()),
                "text": t,
                "created_at": now,
                "total_days_assigned": 5,
                "completed_days": [],
            }
        )
    user = state["users"][req.username]
    user["goal"] = req.goal
    user["mood"] = req.mood
    user["difficulty"] = req.difficulty
    user["habits"] = habits
    monday = datetime.date.today() - datetime.timedelta(days=datetime.date.today().weekday())
    user["week_start"] = monday.isoformat()
    user["week_end"] = (monday + datetime.timedelta(days=6)).isoformat()
    storage.save_state(state)
    return {"habits": habits}


class MarkRequest(BaseModel):
    username: str
    habit_id: str
    date: str
    completed: bool


@app.post("/mark_habit")
def mark_habit(r: MarkRequest):
    state = storage.get_state()
    ensure_user_exists(state, r.username)
    user = state["users"][r.username]
    hid = r.habit_id
    found = None
    for h in user.get("habits", []):
        if h["id"] == hid:
            found = h
            break
    if not found:
        raise HTTPException(status_code=404, detail="Habit not found")
    if r.completed:
        if r.date not in found["completed_days"]:
            found["completed_days"].append(r.date)
            user["xp"] = user.get("xp", 0) + 10
            last = user.get("last_complete_date")
            if last != r.date:
                if last:
                    prev = datetime.date.fromisoformat(last)
                    cur = datetime.date.fromisoformat(r.date)
                    if (cur - prev).days == 1:
                        user["streak"] = user.get("streak", 0) + 1
                    else:
                        user["streak"] = 1
                else:
                    user["streak"] = 1
                user["last_complete_date"] = r.date
    else:
        if r.date in found["completed_days"]:
            found["completed_days"].remove(r.date)
            user["xp"] = max(0, user.get("xp", 0) - 10)
    storage.save_state(state)
    return {"success": True, "xp": user.get("xp", 0), "streak": user.get("streak", 0)}


class FriendReq(BaseModel):
    username: str
    friend: str


@app.post("/add_friend")
def add_friend(r: FriendReq):
    state = storage.get_state()
    ensure_user_exists(state, r.username)
    ensure_user_exists(state, r.friend)
    if r.friend not in state["users"][r.username]["friends"]:
        state["users"][r.username]["friends"].append(r.friend)
    if r.username not in state["users"][r.friend]["friends"]:
        state["users"][r.friend]["friends"].append(r.username)
    storage.save_state(state)
    return {"success": True}


class AssignReq(BaseModel):
    from_user: str
    to_user: str
    text: str


@app.post("/assign_task")
def assign_task(r: AssignReq):
    state = storage.get_state()
    ensure_user_exists(state, r.from_user)
    ensure_user_exists(state, r.to_user)
    entry = {
        "id": str(uuid.uuid4()),
        "from": r.from_user,
        "text": r.text,
        "created_at": datetime.datetime.utcnow().isoformat(),
        "done": False,
    }
    state["users"][r.to_user].setdefault("assigned_to_me", []).append(entry)
    storage.save_state(state)
    return {"success": True, "entry": entry}


class GroupReq(BaseModel):
    username: str
    group: str


@app.post("/create_group")
def create_group(r: GroupReq):
    state = storage.get_state()
    state.setdefault("groups", {})
    if r.group in state["groups"]:
        raise HTTPException(status_code=400, detail="Group exists")
    state["groups"][r.group] = {"members": [r.username], "created_at": datetime.datetime.utcnow().isoformat()}
    ensure_user_exists(state, r.username)
    state["users"][r.username].setdefault("groups", []).append(r.group)
    storage.save_state(state)
    return {"success": True}


@app.post("/join_group")
def join_group(r: GroupReq):
    state = storage.get_state()
    if r.group not in state.get("groups", {}):
        raise HTTPException(status_code=404, detail="Group not found")
    ensure_user_exists(state, r.username)
    if r.username not in state["groups"][r.group]["members"]:
        state["groups"][r.group]["members"].append(r.username)
    if r.group not in state["users"][r.username].get("groups", []):
        state["users"][r.username].setdefault("groups", []).append(r.group)
    storage.save_state(state)
    return {"success": True}


class MessageReq(BaseModel):
    username: str
    group: str
    text: str


@app.post("/post_message")
def post_message(r: MessageReq):
    state = storage.get_state()
    state.setdefault("messages", [])
    msg = {
        "id": str(uuid.uuid4()),
        "username": r.username,
        "group": r.group,
        "text": r.text,
        "ts": datetime.datetime.utcnow().isoformat(),
    }
    state["messages"].append(msg)
    storage.save_state(state)
    return {"success": True, "message": msg}


@app.get("/get_messages")
def get_messages(group: str, after: Optional[str] = None):
    state = storage.get_state()
    msgs = [m for m in state.get("messages", []) if m["group"] == group]
    if after:
        msgs = [m for m in msgs if m["ts"] > after]
    return {"messages": msgs}


@app.get("/leaderboard")
def leaderboard(group: str):
    state = storage.get_state()
    if group not in state.get("groups", {}):
        raise HTTPException(status_code=404, detail="Group not found")
    members = state["groups"][group]["members"]
    scores = []
    today = datetime.date.today().isoformat()
    for m in members:
        u = state["users"].get(m, {})
        total = max(1, len(u.get("habits", [])) + len(u.get("assigned_to_me", [])))
        completed = 0
        for h in u.get("habits", []):
            if today in h.get("completed_days", []):
                completed += 1
        scores.append(
            {
                "user": m,
                "completed": completed,
                "total": total,
                "xp": u.get("xp", 0),
                "streak": u.get("streak", 0),
            }
        )
    scores = sorted(scores, key=lambda x: (x["completed"], x["xp"]), reverse=True)
    return {"scores": scores}


@app.get("/user_state")
def user_state(username: str):
    state = storage.get_state()
    ensure_user_exists(state, username)
    return state["users"][username]


@app.get("/weekly_summary")
def weekly_summary(username: str):
    state = storage.get_state()
    ensure_user_exists(state, username)
    u = state["users"][username]
    habits = u.get("habits", [])
    ws = u.get("week_start") or (
        datetime.date.today() - datetime.timedelta(days=datetime.date.today().weekday())
    ).isoformat()
    we = u.get("week_end") or (datetime.date.fromisoformat(ws) + datetime.timedelta(days=6)).isoformat()
    return {"summary": ai.generate_weekly_summary(u.get("goal", "Your goal"), habits, ws, we)}
