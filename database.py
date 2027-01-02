import sqlite3
import json
from datetime import datetime

DB_NAME = "examforge.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT,
            total_questions INTEGER,
            total_units INTEGER,
            paper_data TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_paper(paper, subject="General"):
    conn = get_connection()
    cursor = conn.cursor()

    questions = (
        paper.get("unit_one_mcqs", [])
        + paper.get("unit_two_questions", [])
        + paper.get("unit_three_questions", [])
    )

    cursor.execute("""
        INSERT INTO papers (
            title,
            subject,
            total_questions,
            total_units,
            paper_data,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        paper.get("title", "Question Paper Generator"),
        subject,
        len(questions),
        3,
        json.dumps(paper),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    paper_id = cursor.lastrowid
    conn.close()

    return paper_id


def get_paper_history(limit=100):
    conn = get_connection()
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            title,
            subject,
            total_questions,
            total_units,
            created_at
        FROM papers
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    records = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return records


def get_paper_by_id(paper_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT paper_data FROM papers WHERE id = ?",
        (paper_id,)
    )

    result = cursor.fetchone()
    conn.close()

    if result:
        return json.loads(result[0])

    return None


def get_admin_statistics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM papers")
    total_papers = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(total_questions), 0)
        FROM papers
    """)
    total_questions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT subject)
        FROM papers
    """)
    total_subjects = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            DATE(created_at) AS date,
            COUNT(*) AS paper_count
        FROM papers
        GROUP BY DATE(created_at)
        ORDER BY date
    """)

    daily_activity = cursor.fetchall()

    cursor.execute("""
        SELECT
            subject,
            COUNT(*) AS paper_count
        FROM papers
        GROUP BY subject
        ORDER BY paper_count DESC
    """)

    subject_stats = cursor.fetchall()

    conn.close()

    return {
        "total_papers": total_papers,
        "total_questions": total_questions,
        "total_subjects": total_subjects,
        "daily_activity": [
            {
                "date": row[0],
                "paper_count": row[1]
            }
            for row in daily_activity
        ],
        "subject_stats": [
            {
                "subject": row[0],
                "paper_count": row[1]
            }
            for row in subject_stats
        ]
    }
