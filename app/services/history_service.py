"""Persistent processing history."""

import sqlite3

from datetime import datetime, timezone
from contextlib import closing
from pathlib import Path

from app.config import DATABASE_FILE
from app.errors import StorageError


class HistoryService:

    def __init__(self):

        self.database = DATABASE_FILE
        self.initialize()

    def connect(self):

        connection = sqlite3.connect(
            self.database,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize(self):

        with closing(self.connect()) as connection:

            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_name TEXT NOT NULL,
                    output_path TEXT,
                    processed_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    width INTEGER,
                    height INTEGER
                )
                """
            )

            connection.commit()

    def add(
        self,
        original_name,
        output_path=None,
        status="completed",
        width=None,
        height=None,
    ):

        try:

            with closing(self.connect()) as connection:

                cursor = connection.execute(
                    """
                    INSERT INTO history (
                        original_name,
                        output_path,
                        processed_at,
                        status,
                        width,
                        height
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        Path(original_name).name,
                        str(output_path)
                        if output_path else None,
                        datetime.now(
                            timezone.utc
                        ).isoformat(),
                        status,
                        width,
                        height,
                    ),
                )

                connection.commit()

                return cursor.lastrowid

        except sqlite3.Error:
            raise StorageError("history_error") from None

    def update_output(self, record_id, output_path):

        with closing(self.connect()) as connection:

            connection.execute(
                """
                UPDATE history
                SET output_path = ?
                WHERE id = ?
                """,
                (
                    str(output_path),
                    record_id,
                ),
            )

            connection.commit()

    def get_all(self):

        with closing(self.connect()) as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM history
                ORDER BY id DESC
                """
            ).fetchall()

            return [dict(row) for row in rows]

    def clear(self):

        with closing(self.connect()) as connection:

            connection.execute(
                "DELETE FROM history"
            )

            connection.commit()