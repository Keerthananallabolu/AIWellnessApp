# Friends.py — Updated for Streamlit 1.26, with friend requests + groups + JS refresh
import streamlit as st
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# --------------------------------------------------------
# PAGE CONFIG (must be the first Streamlit command)
# --------------------------------------------------------
st.set_page_config(page_title="Friends", page_icon="👥", layout="wide")

# --------------------------------------------------------
# FIX PATH (project root)
# --------------------------------------------------------
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

SOCIAL_FILE = Path(ROOT) / "social_data.json"
CSS_FILE = Path(ROOT) / "style.css"

# --------------------------------------------------------
# LOAD CSS
# --------------------------------------------------------
if CSS_FILE.exists():
    st.markdown(
        f"<link rel='stylesheet' href='file://{CSS_FILE}' />",
        unsafe_allow_html=True,
    )

# --------------------------------------------------------
# DEFAULT SOCIAL DATA
# --------------------------------------------------------
DEFAULT_SOCIAL = {
    "friends": [],
    "friend_requests": [],
    "groups": []
}

# --------------------------------------------------------
# READ / WRITE JSON
# --------------------------------------------------------
def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

                # ensure required keys exist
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
        st.error(f"Error saving: {e}")

social = load_json(SOCIAL_FILE, DEFAULT_SOCIAL)

# --------------------------------------------------------
# PAGE HEADER
# --------------------------------------------------------
st.markdown(
    """
    <div class='hero fade-in' role="banner" aria-label="Friends and Groups Header">
        <h1>👥 Friends & Groups</h1>
        <p>Connect with others, form groups, and grow together!</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()

# --------------------------------------------------------
# USERNAME (Shared across app)
# --------------------------------------------------------
username = st.text_input(
    "Your display name",
    placeholder="Enter your name",
    key="friends_username"
)

if not username.strip():
    st.warning("Please enter your name to access friends & groups.")
    st.stop()

# --------------------------------------------------------
# FRIENDS LIST
# --------------------------------------------------------
st.subheader("🧑‍🤝‍🧑 Your Friends")

if social["friends"]:
    for f in social["friends"]:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(
                f"<div class='card fade-in'><strong>{f}</strong></div>",
                unsafe_allow_html=True,
            )
        with col2:
            if st.button(f"Remove {f}", key=f"remove_{f}"):
                social["friends"].remove(f)
                save_json(SOCIAL_FILE, social)
                st.experimental_rerun()
else:
    st.info("You have no friends yet.")

st.divider()

# --------------------------------------------------------
# SEND FRIEND REQUEST
# --------------------------------------------------------
st.subheader("➕ Send Friend Request")

new_friend = st.text_input("Friend's name", placeholder="e.g., Rohan")

if st.button("Send Request", key="send_request_btn"):
    if not new_friend.strip():
        st.warning("Enter a name before sending a request.")
    else:
        request = {
            "from": username,
            "to": new_friend.strip(),
            "time": datetime.now().strftime("%I:%M %p")
        }
        social["friend_requests"].append(request)
        save_json(SOCIAL_FILE, social)
        st.success(f"Friend request sent to {new_friend}!")

st.divider()

# --------------------------------------------------------
# FRIEND REQUESTS (Incoming)
# --------------------------------------------------------
st.subheader("📥 Friend Requests")

incoming_reqs = [r for r in social["friend_requests"] if r["to"] == username]

if incoming_reqs:
    for req in incoming_reqs:
        colA, colB, colC = st.columns([4, 2, 2])
        with colA:
            st.markdown(
                f"<div class='card fade-in'><strong>{req['from']}</strong> wants to be your friend.</div>",
                unsafe_allow_html=True
            )
        with colB:
            if st.button("Accept", key=f"acc_{req['from']}"):
                # Add to friends
                social["friends"].append(req["from"])
                social["friend_requests"].remove(req)
                save_json(SOCIAL_FILE, social)
                st.experimental_rerun()
        with colC:
            if st.button("Reject", key=f"rej_{req['from']}"):
                social["friend_requests"].remove(req)
                save_json(SOCIAL_FILE, social)
                st.experimental_rerun()
else:
    st.info("No incoming requests.")

st.divider()

# --------------------------------------------------------
# GROUPS SECTION
# --------------------------------------------------------
st.subheader("🏘️ Groups")

if social["groups"]:
    for g in social["groups"]:
        st.markdown(
            f"<div class='card fade-in'><strong>{g['name']}</strong> — {', '.join(g['members'])}</div>",
            unsafe_allow_html=True
        )
else:
    st.info("No groups created yet.")

st.divider()

# --------------------------------------------------------
# CREATE NEW GROUP
# --------------------------------------------------------
st.subheader("➕ Create a New Group")

group_name = st.text_input("Group name", placeholder="e.g., Wellness Squad")

if st.button("Create Group", key="create_group_btn"):
    if not group_name.strip():
        st.warning("Enter a group name before creating.")
    else:
        new_group = {"name": group_name.strip(), "members": [username]}
        social["groups"].append(new_group)
        save_json(SOCIAL_FILE, social)
        st.success(f"Group '{group_name}' created!")
        st.experimental_rerun()

st.divider()

# --------------------------------------------------------
# JOIN EXISTING GROUP
# --------------------------------------------------------
st.subheader("🔗 Join Group")

group_to_join = st.selectbox(
    "Choose a group to join",
    ["Select..."] + [g["name"] for g in social["groups"]]
)

if st.button("Join", key="join_group_btn"):
    if group_to_join != "Select...":
        for g in social["groups"]:
            if g["name"] == group_to_join:
                if username not in g["members"]:
                    g["members"].append(username)
                    save_json(SOCIAL_FILE, social)
                    st.success(f"You joined '{g['name']}'!")
                    st.experimental_rerun()
                else:
                    st.info("You are already a member.")
    else:
        st.warning("Pick a group first.")

# --------------------------------------------------------
# AUTO-REFRESH (5 seconds)
# --------------------------------------------------------
REFRESH_MS = 5000

st.markdown(
    f"""
    <script>
    if (!window.__streamlit_friends_refresh_set) {{
        window.__streamlit_friends_refresh_set = true;
        setTimeout(function() {{
            window.location.reload(); 
        }}, {REFRESH_MS});
    }}
    </script>
    """,
    unsafe_allow_html=True
)

# --------------------------------------------------------
# FOOTER
# --------------------------------------------------------
st.markdown(
    "<div style='opacity:0.6; margin-top:20px; text-align:center;'>Friends & Groups by AIWellnessApp</div>",
    unsafe_allow_html=True,
)
