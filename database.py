
import sqlite3
from pathlib import Path
from datetime import datetime


# Database file will be created inside the project folder.
DATABASE_PATH = Path(__file__).resolve().parent / "study_planner.db"


def get_connection():
    """Create a connection to the SQLite database."""

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create the topic progress table if it does not exist."""

    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS topic_progress (

                unit_name TEXT NOT NULL,

                topic_name TEXT NOT NULL,

                status TEXT NOT NULL
                    CHECK(status IN ('Pending', 'Completed', 'Difficult')),

                updated_at TEXT NOT NULL,

                PRIMARY KEY (unit_name, topic_name)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def update_topic_status(unit_name, topic_name, status):
    """Insert or update the progress status of a topic."""

    allowed_statuses = ["Pending", "Completed", "Difficult"]

    if status not in allowed_statuses:
        raise ValueError("Invalid topic status.")

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO topic_progress (
                unit_name,
                topic_name,
                status,
                updated_at
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(unit_name, topic_name)
            DO UPDATE SET
                status = excluded.status,
                updated_at = excluded.updated_at
        """, (
            unit_name,
            topic_name,
            status,
            datetime.now().isoformat(timespec="seconds")
        ))

        connection.commit()

    finally:
        connection.close()


def get_all_progress():
    """Retrieve the progress of all saved topics."""

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT unit_name, topic_name, status, updated_at
            FROM topic_progress
            ORDER BY unit_name, topic_name
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


def get_completed_topics():
    """Return all completed topic names."""

    progress = get_all_progress()

    return [
        item["topic_name"]
        for item in progress
        if item["status"] == "Completed"
    ]


def get_difficult_topics():
    """Return all difficult topic names."""

    progress = get_all_progress()

    return [
        item["topic_name"]
        for item in progress
        if item["status"] == "Difficult"
    ]


def get_topic_status(unit_name, topic_name):
    """Get the saved status of a particular topic."""

    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT status
            FROM topic_progress
            WHERE unit_name = ? AND topic_name = ?
        """, (unit_name, topic_name))

        result = cursor.fetchone()

        return result["status"] if result else "Pending"

    finally:
        connection.close()
