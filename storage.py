import sqlite3
import json
from contextlib import contextmanager
from typing import Dict, Any, List, Optional
from config import settings

class Database:
    def __init__(self, db_path: str = settings.DB_PATH):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.commit()
            conn.close()

    def _init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Candidates table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT,
                    phone TEXT,
                    skills TEXT,
                    experience INTEGER,
                    projects TEXT,
                    raw_text TEXT,
                    file_path TEXT,
                    status TEXT DEFAULT 'parsed'
                )
            """)
            # Jobs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    required_skills TEXT,
                    min_experience INTEGER
                )
            """)

    def insert_candidate(self, candidate_data: Dict[str, Any]) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO candidates (name, email, phone, skills, experience, projects, raw_text, file_path, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                candidate_data.get("name", "Unknown"),
                candidate_data.get("email", ""),
                candidate_data.get("phone", ""),
                json.dumps(candidate_data.get("skills", [])),
                candidate_data.get("experience_years", 0),
                json.dumps(candidate_data.get("projects", [])),
                candidate_data.get("raw_text", ""),
                candidate_data.get("file_path", ""),
                candidate_data.get("status", "parsed")
            ))
            return cursor.lastrowid

    def get_candidate(self, candidate_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

    def get_all_candidates(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM candidates")
            return [dict(row) for row in cursor.fetchall()]

    def insert_job(self, job_data: Dict[str, Any]) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO jobs (title, description, required_skills, min_experience)
                VALUES (?, ?, ?, ?)
            """, (
                job_data.get("title", ""),
                job_data.get("description", ""),
                json.dumps(job_data.get("required_skills", [])),
                job_data.get("min_experience", 0)
            ))
            return cursor.lastrowid

    def get_job(self, job_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

db = Database()
