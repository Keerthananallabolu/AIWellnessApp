import json, os, threading
from typing import Dict, Any

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "wellness_data.json")
_lock = threading.Lock()


def _read():
    if not os.path.exists(DATA_FILE):
        return {"users": {}, "groups": {}, "messages": []}
    with _lock:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except Exception:
                return {"users": {}, "groups": {}, "messages": []}


def _write(data):
    with _lock:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


def get_state() -> Dict[str, Any]:
    return _read()


def save_state(state: Dict[str, Any]):
    _write(state)
