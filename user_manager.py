import os
import json
from datetime import datetime

USERS_DIR = "users"


def get_user_file(username):
    return os.path.join(USERS_DIR, f"{username.lower()}.json")


def load_user(username):
    os.makedirs(USERS_DIR, exist_ok=True)
    path = get_user_file(username)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    else:
        user = {
            "username": username,
            "history": [],
            "q_table": {},
            "last_mood": None,
            "last_song_type": None,
        }
        save_user(user)
        return user


def save_user(user):
    path = get_user_file(user["username"])
    with open(path, "w") as f:
        json.dump(user, f, indent=2)


def log_interaction(user, mood, song_type, song, reward):
    user["history"].append(
        {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mood": mood,
            "song_type": song_type,
            "song": song,
            "reward": reward,
        }
    )
    user["last_mood"] = mood
    user["last_song_type"] = song_type
    update_q_table(user, mood, song_type, reward)
    save_user(user)


def update_q_table(user, mood, song_type, reward, alpha=0.5, gamma=0.9):
    if "q_table" not in user:
        user["q_table"] = {}
    if mood not in user["q_table"]:
        user["q_table"][mood] = {}
    if song_type not in user["q_table"][mood]:
        user["q_table"][mood][song_type] = 0
    old_q = user["q_table"][mood][song_type]
    user["q_table"][mood][song_type] = old_q + alpha * (
        reward + gamma * max(user["q_table"][mood].values(), default=0) - old_q
    )
