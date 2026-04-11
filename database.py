import os
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()


class Database:

    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL")
        if not self.database_url:
            raise ValueError("DATABASE_URL not found in environment variables")
        self.init_db()

    def get_connection(self):
        conn = psycopg2.connect(self.database_url)
        return conn


    def init_db(self):

        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT UNIQUE,
            username TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_profiles (
            id SERIAL PRIMARY KEY,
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
            "SELECT id FROM users WHERE telegram_id = %s",
            (telegram_id,)
        )

        user = cursor.fetchone()

        if user:
            user_id = user[0]

        else:

            cursor.execute(
                "INSERT INTO users (telegram_id, username) VALUES (%s, %s) RETURNING id",
                (telegram_id, username)
            )

            user_id = cursor.fetchone()[0]
            conn.commit()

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
            job_type,
            experience,
            experience_text,
            skills,
            conditions,
            priority,
            hours
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            user_id,
            data.get("name"),
            data.get("contact"),
            data.get("disability"),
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
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
        SELECT * FROM job_profiles
        ORDER BY created_at DESC
        """)

        profiles = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return profiles