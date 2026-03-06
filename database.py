import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    def __init__(self, db_path: str = "work_experience.db"):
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
                telegram_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS work_experience (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                company_name TEXT NOT NULL,
                position TEXT NOT NULL,
                years_of_experience TEXT,
                responsibilities TEXT,
                start_date TEXT,
                end_date TEXT,
                is_current_job INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        conn.commit()
        conn.close()

    def get_or_create_user(self, telegram_id: int, username: str = None, 
                           first_name: str = None, last_name: str = None) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (telegram_id,))
        result = cursor.fetchone()
        
        if result:
            user_id = result["id"]
        else:
            cursor.execute(
                "INSERT INTO users (telegram_id, username, first_name, last_name) VALUES (?, ?, ?, ?)",
                (telegram_id, username, first_name, last_name)
            )
            conn.commit()
            user_id = cursor.lastrowid
        
        conn.close()
        return user_id

    def save_work_experience(self, user_id: int, company_name: str, position: str,
                             years_of_experience: str = None, responsibilities: str = None,
                             start_date: str = None, end_date: str = None,
                             is_current_job: bool = False) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO work_experience 
            (user_id, company_name, position, years_of_experience, responsibilities, 
             start_date, end_date, is_current_job)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, company_name, position, years_of_experience, responsibilities,
              start_date, end_date, 1 if is_current_job else 0))
        
        conn.commit()
        experience_id = cursor.lastrowid
        conn.close()
        
        return experience_id

    def get_user_experiences(self, telegram_id: int) -> List[Dict[str, Any]]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT we.* FROM work_experience we
            JOIN users u ON we.user_id = u.id
            WHERE u.telegram_id = ?
            ORDER BY we.created_at DESC
        """, (telegram_id,))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return results
