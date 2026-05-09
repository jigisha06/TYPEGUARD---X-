"""SQLite database for TYPEGUARD X Render backend."""
import os
import sqlite3
from datetime import datetime

DB_PATH = os.environ.get("TYPEGUARD_DB_PATH", os.path.join(os.path.dirname(__file__), "typeguard.db"))


def _get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = _get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            wpm REAL NOT NULL,
            avg_delay REAL NOT NULL,
            mode TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS login_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            score INTEGER,
            status TEXT,
            risk_level TEXT,
            message TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def create_user(username: str, password_hash: str, wpm: float, avg_delay: float, mode: str):
    init_db()
    conn = _get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, wpm, avg_delay, mode, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (username, password_hash, wpm, avg_delay, mode, datetime.utcnow().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def get_user(username: str):
    init_db()
    conn = _get_connection()
    try:
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def add_attempt(username: str, score, status: str, risk_level: str, message: str):
    init_db()
    conn = _get_connection()
    try:
        conn.execute(
            "INSERT INTO login_attempts (username, score, status, risk_level, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (username, score, status, risk_level, message, datetime.utcnow().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def list_attempts(limit: int = 20):
    init_db()
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM login_attempts ORDER BY id DESC LIMIT ?", (int(limit),)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def count_users():
    init_db()
    conn = _get_connection()
    try:
        return conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    finally:
        conn.close()
