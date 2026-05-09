"""
GG - Database Layer
Uses SQLite (local, on-device, no external server needed)
All data stays on the user's device — privacy first.
"""

import sqlite3
import os

# Database file lives in the backend folder
DB_PATH = os.path.join(os.path.dirname(__file__), "../../../gg_local.db")

def get_connection():
    """Return a SQLite connection with row factory for dict-style access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us do row["column"] instead of row[0]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """
    Create all tables on first launch.
    Matches the Local Data Architecture from GG diagram (Pipeline 11).
    """
    conn = get_connection()
    cursor = conn.cursor()

    # --- USERS table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT,
            created_at  TEXT DEFAULT (datetime('now')),
            consent_flags TEXT DEFAULT '{}'
        )
    """)

    # --- TASKS table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            task_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            title           TEXT NOT NULL,
            description     TEXT,
            category        TEXT,           -- Academic, Work, Personal, Health, Finance, Other
            due_date        TEXT,
            priority        INTEGER DEFAULT 1,
            difficulty_score REAL DEFAULT 5.0,
            points          INTEGER DEFAULT 0,
            status          TEXT DEFAULT 'pending',  -- pending, completed, excused
            created_at      TEXT DEFAULT (datetime('now')),
            updated_at      TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # --- MOOD LOGS table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_logs (
            mood_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            mood_score  REAL,               -- 1 to 10
            mood_label  TEXT,               -- Stressed, Overwhelmed, Motivated, etc.
            timestamp   TEXT DEFAULT (datetime('now')),
            notes       TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # --- HABITS table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            habit_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            name        TEXT NOT NULL,
            frequency   TEXT,               -- daily, weekly
            target      INTEGER,
            streak      INTEGER DEFAULT 0,
            longest_streak INTEGER DEFAULT 0,
            notes       TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # --- SPENDING LOGS table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS spending_logs (
            spend_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            amount      REAL,
            category    TEXT,
            timestamp   TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # --- SCORES table (Pipeline 10) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            score_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            module_type     TEXT,           -- tasks, mood, spending, goals, habits, time, personal
            points          INTEGER DEFAULT 0,
            streak_multiplier REAL DEFAULT 1.0,
            life_score      REAL DEFAULT 0,
            tier            TEXT DEFAULT 'Iron',  -- Iron, Bronze, Silver, Gold, Platinum
            timestamp       TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # --- STREAKS table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS streaks (
            streak_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            current_streak  INTEGER DEFAULT 0,
            best_streak     INTEGER DEFAULT 0,
            last_active_date TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    # --- QUESTS table (Pipeline 9) ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quests (
            quest_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            title           TEXT NOT NULL,
            description     TEXT,
            points_reward   INTEGER,
            start_date      TEXT DEFAULT (datetime('now')),
            end_date        TEXT,
            status          TEXT DEFAULT 'active',  -- active, completed, expired
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ GG Database initialised successfully.")
