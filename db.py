import sqlite3
from typing import Iterable


def init_db(db_path: str) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS processed_messages (
                message_id TEXT PRIMARY KEY,
                sender TEXT,
                received_at TEXT
            )
            """
        )
        conn.commit()


def has_message(db_path: str, message_id: str) -> bool:
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT 1 FROM processed_messages WHERE message_id = ? LIMIT 1",
            (message_id,),
        ).fetchone()
        return row is not None


def mark_message(
    db_path: str, message_id: str, sender: str | None, received_at: str | None
) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO processed_messages (message_id, sender, received_at)
            VALUES (?, ?, ?)
            """,
            (message_id, sender, received_at),
        )
        conn.commit()


def bulk_mark(
    db_path: str, rows: Iterable[tuple[str, str | None, str | None]]
) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.executemany(
            """
            INSERT OR IGNORE INTO processed_messages (message_id, sender, received_at)
            VALUES (?, ?, ?)
            """,
            list(rows),
        )
        conn.commit()
