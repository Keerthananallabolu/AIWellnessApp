# Chat.py — Streamlit 1.26 compatible, JS auto-refresh, chat bubbles, JSON safe
import streamlit as st
import json
import os
import sys
from pathlib import Path
from datetime import datetime
#--------------------


# ---------------------------------------------
# PAGE CONFIG — MUST BE FIRST STREAMLIT COMMAND
# ---------------------------------------------
st.set_page_config(page_title="Chat", page_icon="💬", layout="wide")

# ---------------------------------------------
# FIX IMPORT PATH (Root path for notify/chat.js)
# ---------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

CHAT_FILE = Path(ROOT) / "chat_data.json"
CSS_FILE = Path(ROOT) / "style.css"
CHAT_JS = Path(ROOT) / "chat.js"

# ---------------------------------------------
# LOAD CSS
# ---------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True,
    )

# ---------------------------------------------
# JSON LOADER
# ---------------------------------------------
DEFAULT_CHAT = {"messages": []}

def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
                if "messages" not in d:
                    d["messages"] = []
                return d
    except:
        pass
    return default.copy()

def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        st.error(f"Error saving chat: {e}")

chat_data = load_json(CHAT_FILE, DEFAULT_CHAT)

# ------------------------------------------------
# PAGE HEADER
# ------------------------------------------------
st.markdown(
    """
    <div class='hero fade-in' role="banner" aria-label="Chat Page Header">
        <h1>💬 Group Chat</h1>
        <p>Chat with your wellness group and stay motivated.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# ------------------------------------------------
# USERNAME FIELD
# ------------------------------------------------
username = st.text_input(
    "Your display name",
    placeholder="Enter your name",
    key="chat_username"
)

if not username.strip():
    st.warning("Please enter your name to continue chatting.")
    st.stop()

st.divider()

# ------------------------------------------------
# SHOW CHAT MESSAGES
# ------------------------------------------------
st.subheader("📨 Messages")

if chat_data["messages"]:
    for msg in chat_data["messages"]:
        sender = msg["sender"]
        text = msg["text"]
        time = msg["time"]

        # Chat bubble UI
        bubble_class = "bubble-me" if sender == username else "bubble-them"

        st.markdown(
            f"""
            <div class="{bubble_class}">
                <strong>{sender}</strong><br>
                {text}
                <div class="time">{time}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    st.info("No messages yet. Start the conversation!")

# ------------------------------------------------
# SEND MESSAGE
# ------------------------------------------------
st.subheader("✉️ Send a message")

message = st.text_input("Message", key="chat_msg")

if st.button("Send", key="send_msg_btn"):
    if message.strip():
        new_msg = {
            "sender": username,
            "text": message.strip(),
            "time": datetime.now().strftime("%I:%M %p"),
        }
        chat_data["messages"].append(new_msg)
        save_json(CHAT_FILE, chat_data)
        st.experimental_rerun()
    else:
        st.warning("Type a message before sending.")

st.divider()

# ------------------------------------------------
# AUTO-REFRESH (JavaScript — works in all Streamlit versions)
# ------------------------------------------------
REFRESH_MS = 5000  # 5 seconds

st.markdown(
    f"""
    <script>
    if (!window.__streamlit_chat_refresh_set) {{
        window.__streamlit_chat_refresh_set = true;
        setTimeout(function() {{
            window.location.reload();
        }}, {REFRESH_MS});
    }}
    </script>
    """,
    unsafe_allow_html=True
)

# ------------------------------------------------
# CHAT.JS (optional animations)
# ------------------------------------------------
if CHAT_JS.exists():
    st.markdown(
        f"""
        <script src="file://{CHAT_JS}"></script>
        """,
        unsafe_allow_html=True
    )

# ------------------------------------------------
# FOOTER
# ------------------------------------------------
st.markdown(
    "<div style='opacity:0.6; margin-top:20px; text-align:center;'>Chat powered by AIWellnessApp 💙</div>",
    unsafe_allow_html=True,
)
