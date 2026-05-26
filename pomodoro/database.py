import sqlite3
import os
import datetime


class Database:
    def __init__(self):
        db_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self._db_path = os.path.join(db_dir, "pomodoro_data.db")
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self._db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL,
                    mode TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_sessions_date ON sessions(date)
            """)

    def record_session(self, duration_seconds: int, mode: str):
        today = datetime.date.today().isoformat()
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                "INSERT INTO sessions (date, duration_seconds, mode) VALUES (?, ?, ?)",
                (today, duration_seconds, mode),
            )

    def get_today_stats(self) -> tuple:
        today = datetime.date.today().isoformat()
        with sqlite3.connect(self._db_path) as conn:
            row = conn.execute(
                "SELECT COUNT(*), COALESCE(SUM(duration_seconds), 0) FROM sessions WHERE date = ?",
                (today,),
            ).fetchone()
        return row[0], row[1]
