import sqlite3
import json
from pathlib import Path
from datetime import datetime, date


# Database stored beside this Python file
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "examforge.db"


def get_connection():
    """Create SQLite database connection."""
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create database tables if they do not exist."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS papers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                subject TEXT NOT NULL,
                total_questions INTEGER DEFAULT 0,
                total_units INTEGER DEFAULT 0,
                total_marks INTEGER DEFAULT 30,
                paper_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()


def save_paper(paper, subject="General"):
    """Save generated question paper and return its ID."""

    if not isinstance(paper, dict):
        raise ValueError("Paper must be a dictionary.")

    paper_json = json.dumps(
        paper,
        ensure_ascii=False
    )

    statistics = paper.get("statistics", {})

    title = paper.get(
        "title",
        "ExamForge AI Question Paper"
    )

    total_questions = statistics.get(
        "total_questions",
        0
    )

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_connection() as connection:

        cursor = connection.execute(
            """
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
            """,
            (
                title,
                subject,
                total_questions,
                3,
                30,
                paper_json,
                created_at
            )
        )

        connection.commit()

        return cursor.lastrowid


def get_paper_history(limit=100):
    """Return recent question papers as dictionaries."""

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                id,
                title,
                subject,
                total_questions,
                total_units,
                total_marks,
                created_at
            FROM papers
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()

    return [dict(row) for row in rows]


def get_paper_by_id(paper_id):
    """Retrieve a saved question paper by its ID."""

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT paper_json
            FROM papers
            WHERE id = ?
            """,
            (paper_id,)
        ).fetchone()

    if row is None:
        return None

    try:
        return json.loads(row["paper_json"])

    except (json.JSONDecodeError, TypeError):
        return None


def get_admin_statistics():
    """Calculate statistics for the admin dashboard."""

    with get_connection() as connection:

        total_papers = connection.execute(
            "SELECT COUNT(*) FROM papers"
        ).fetchone()[0]

        total_questions = connection.execute(
            """
            SELECT COALESCE(SUM(total_questions), 0)
            FROM papers
            """
        ).fetchone()[0]

        subject_rows = connection.execute(
            """
            SELECT
                subject,
                COUNT(*) AS paper_count
            FROM papers
            GROUP BY subject
            ORDER BY paper_count DESC
            """
        ).fetchall()

        daily_rows = connection.execute(
            """
            SELECT
                DATE(created_at) AS day,
                COUNT(*) AS paper_count
            FROM papers
            GROUP BY DATE(created_at)
            ORDER BY day ASC
            LIMIT 30
            """
        ).fetchall()

    subject_stats = [
        dict(row) for row in subject_rows
    ]

    daily_activity = [
        dict(row) for row in daily_rows
    ]

    return {
        "total_papers": total_papers,
        "total_questions": total_questions,
        "subject_stats": subject_stats,
        "daily_activity": daily_activity
    }


def delete_paper(paper_id):
    """Delete a saved question paper."""

    with get_connection() as connection:

        cursor = connection.execute(
            "DELETE FROM papers WHERE id = ?",
            (paper_id,)
        )

        connection.commit()

        return cursor.rowcount > 0
