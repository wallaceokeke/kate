import db_manager
import sqlite3
import random

DB_PATH = "kate_users.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            last_mood TEXT,
            last_song_type TEXT
        )
        """
        )
        c.execute(
            """
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            date TEXT,
            mood TEXT,
            song_type TEXT,
            song TEXT,
            reward INTEGER
        )
        """
        )
        c.execute(
            """
        CREATE TABLE IF NOT EXISTS q_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            mood TEXT,
            song_type TEXT,
            q_value REAL
        )
        """
        )
        conn.commit()


def add_user(username):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO users (username) VALUES (?)", (username,))
        conn.commit()


def update_user(username, last_mood, last_song_type):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            "UPDATE users SET last_mood=?, last_song_type=? WHERE username=?",
            (last_mood, last_song_type, username),
        )
        conn.commit()


def log_history(username, date, mood, song_type, song, reward):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            "INSERT INTO history (username, date, mood, song_type, song, reward) VALUES (?, ?, ?, ?, ?, ?)",
            (username, date, mood, song_type, song, reward),
        )
        conn.commit()


def get_user(username):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        return c.fetchone()


def get_q_value(username, mood, song_type):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            "SELECT q_value FROM q_table WHERE username=? AND mood=? AND song_type=?",
            (username, mood, song_type),
        )
        row = c.fetchone()
        return row[0] if row else 0.0


def set_q_value(username, mood, song_type, q_value):
    with get_connection() as conn:
        c = conn.cursor()
        c.execute(
            """
            INSERT INTO q_table (username, mood, song_type, q_value)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(username, mood, song_type) DO UPDATE SET q_value=excluded.q_value
        """,
            (username, mood, song_type, q_value),
        )
        conn.commit()


def get_best_song_type(username, mood, available_types):
    with get_connection() as conn:
        c = conn.cursor()
        placeholders = ",".join("?" for _ in available_types)
        c.execute(
            f"""
            SELECT song_type, q_value FROM q_table
            WHERE username=? AND mood=? AND song_type IN ({placeholders})
            ORDER BY q_value DESC
        """,
            (username, mood, *available_types),
        )
        row = c.fetchone()
        return row[0] if row else random.choice(available_types)


def suggest_song(username, mood, available_types):
    song_type = get_best_song_type(username, mood, available_types)
