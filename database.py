import sqlite3
from typing import List, Dict, Any


class Database:

    def __init__(self, db_path: str = "job_bot.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        return conn


    def init_db(self):

        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE,
            username TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,

            name TEXT,
            contact TEXT,
            disability TEXT,

            job_type TEXT,
            experience TEXT,
            experience_text TEXT,

            skills TEXT,
            conditions TEXT,

            priority TEXT,
            hours TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """)

        conn.commit()
        conn.close()


    def get_or_create_user(self, telegram_id: int, username: str = None):

        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE telegram_id = ?",
            (telegram_id,)
        )

        user = cursor.fetchone()

        if user:
            user_id = user["id"]

        else:

            cursor.execute(
                "INSERT INTO users (telegram_id, username) VALUES (?, ?)",
                (telegram_id, username)
            )

            conn.commit()

            user_id = cursor.lastrowid

        conn.close()

        return user_id


    def save_profile(self, user_id: int, data: dict):

        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO job_profiles (
            user_id,
            name,
            contact,
            disability,
            job,
            job_type,
            experience,
            experience_text,
            skills,
            conditions,
            priority,
            hours
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            data.get("name"),
            data.get("contact"),
            data.get("disability"),
            data.get("job"),
            data.get("job_type"),
            data.get("experience"),
            data.get("experience_text"),
            data.get("skills"),
            data.get("conditions"),
            data.get("priority"),
            data.get("hours")
        ))

        conn.commit()
        conn.close()


    # ⭐ ФУНКЦІЯ ДЛЯ АДМІНКИ
    def get_all_profiles(self) -> List[Dict[str, Any]]:

        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM job_profiles
        ORDER BY created_at DESC
        """)

        profiles = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return profiles