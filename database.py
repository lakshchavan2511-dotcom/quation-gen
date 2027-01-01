import sqlite3
import json
from datetime import datetime


DB_NAME = "examforge.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            created_at TEXT,
            questions TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_paper(title, questions):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO papers
        (title, created_at, questions)
        VALUES (?, ?, ?)
        """,
        (
            title,
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            json.dumps(questions)
        )
    )

    conn.commit()
    conn.close()


def get_paper_history():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, created_at, questions
        FROM papers
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    history = []

    for row in rows:

        history.append({
            "id": row[0],
            "title": row[1],
            "created_at": row[2],
            "questions": json.loads(row[3])
        })

    return history
