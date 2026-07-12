import os
import sqlite3
import threading
from typing import List, Optional

from app.domain.engagement import EngagementSnapshot


class SQLiteEngagementRepository:
    def __init__(self, database_path: str) -> None:
        if database_path != ":memory:":
            parent = os.path.dirname(os.path.abspath(database_path))
            os.makedirs(parent, exist_ok=True)
        self._connection = sqlite3.connect(
            database_path,
            check_same_thread=False,
        )
        self._connection.execute("PRAGMA journal_mode=WAL")
        self._connection.execute("PRAGMA synchronous=NORMAL")
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS engagements (
                id TEXT PRIMARY KEY,
                snapshot_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        self._connection.commit()
        self._lock = threading.RLock()

    async def add(self, engagement: EngagementSnapshot) -> None:
        with self._lock:
            try:
                self._connection.execute(
                    "INSERT INTO engagements (id, snapshot_json, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (
                        engagement.id,
                        engagement.model_dump_json(),
                        engagement.created_at.isoformat(),
                        engagement.updated_at.isoformat(),
                    ),
                )
                self._connection.commit()
            except sqlite3.IntegrityError as error:
                raise ValueError("Engagement already exists") from error

    async def get(self, engagement_id: str) -> Optional[EngagementSnapshot]:
        with self._lock:
            row = self._connection.execute(
                "SELECT snapshot_json FROM engagements WHERE id = ?",
                (engagement_id,),
            ).fetchone()
        return EngagementSnapshot.model_validate_json(row[0]) if row else None

    async def save(self, engagement: EngagementSnapshot) -> None:
        with self._lock:
            cursor = self._connection.execute(
                "UPDATE engagements SET snapshot_json = ?, updated_at = ? WHERE id = ?",
                (
                    engagement.model_dump_json(),
                    engagement.updated_at.isoformat(),
                    engagement.id,
                ),
            )
            if cursor.rowcount == 0:
                self._connection.rollback()
                raise KeyError(engagement.id)
            self._connection.commit()

    async def list(self) -> List[EngagementSnapshot]:
        with self._lock:
            rows = self._connection.execute(
                "SELECT snapshot_json FROM engagements ORDER BY created_at, id"
            ).fetchall()
        return [EngagementSnapshot.model_validate_json(row[0]) for row in rows]

    def close(self) -> None:
        with self._lock:
            self._connection.close()
