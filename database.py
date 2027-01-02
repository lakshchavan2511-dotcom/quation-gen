import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "examforge.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            subject TEXT,
            total_questions INTEGER DEFAULT 0,
            total_units INTEGER DEFAULT 0,
            total_marks INTEGER DEFAULT 30,
            paper_json TEXT,
            created_at TEXT
        )
    """)

    # Add columns if an older database already exists.
    cursor.execute("PRAGMA table_info(papers)")
    existing_columns = {
        column[1] for column in cursor.fetchall()
    }

    migrations = {
        "total_questions": "INTEGER DEFAULT 0",
        "total_units": "INTEGER DEFAULT 0",
        "total_marks": "INTEGER DEFAULT 30",
        "paper_json": "TEXT",
        "created_at": "TEXT"
    }

    for column_name, column_type in migrations.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE papers ADD COLUMN {column_name} {column_type}"
            )

    conn.commit()
    conn.close()


def save_paper(paper, subject="General"):
    initialize_database()

    statistics = paper.get("statistics", {})
    total_questions = statistics.get("total_questions", 0)
    total_marks = statistics.get("total_marks", 30)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO papers (
            title,
            subject,
            total_questions,
            total_units,
            total_marks,
            paper_json,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        paper.get("title", "ExamForge AI Question Paper"),
        subject,
        total_questions,
        paper.get("total_units", 0),
        total_marks,
        json.dumps(paper),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    paper_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return paper_id


def get_paper_history(limit=100):
    initialize_database()

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, subject, total_questions,
               total_units, total_marks, created_at
        FROM papers
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    records = [dict(row) for row in cursor.fetchall()]
    conn.close()

    return records


def get_paper_by_id(paper_id):
    initialize_database()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT paper_json FROM papers WHERE id = ?",
        (paper_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if result and result[0]:
        return json.loads(result[0])

    return None


def get_admin_statistics():
    initialize_database()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM papers")
    total_papers = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COALESCE(SUM(total_questions), 0) FROM papers"
    )
    total_questions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT subject, COUNT(*) AS paper_count
        FROM papers
        GROUP BY subject
        ORDER BY paper_count DESC
    """)
    subject_stats = [
        {"subject": row[0], "paper_count": row[1]}
        for row in cursor.fetchall()
    ]

    cursor.execute("""
        SELECT DATE(created_at) AS day, COUNT(*) AS paper_count
        FROM papers
        WHERE created_at IS NOT NULL
        GROUP BY DATE(created_at)
        ORDER BY day
    """)
    daily_activity = [
        {"day": row[0], "paper_count": row[1]}
        for row in cursor.fetchall()
    ]

    conn.close()

    return {
        "total_papers": total_papers,
        "total_questions": total_questions,
        "subject_stats": subject_stats,
        "daily_activity": daily_activity
    }


def delete_paper(paper_id):
    initialize_database()

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM papers WHERE id = ?",
        (paper_id,)
    )

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted
