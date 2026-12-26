import json
import sqlite3
from pathlib import Path
from typing import Any


class MemoryStore:
    def __init__(self, db_path: str | Path = ":memory:", session_id: str = "default"):
        self.db_path = str(db_path)
        self.session_id = session_id
        self.working: dict[str, Any] = {}
        self.short_term: list[dict[str, str]] = []
        self.episodic: list[dict[str, Any]] = []
        self.semantic: dict[str, Any] = {}
        self._mem_conn = (
            sqlite3.connect(":memory:", check_same_thread=False)
            if self.db_path == ":memory:"
            else None
        )
        self._init_db()

    def _run(self, query: str, params: tuple[Any, ...] = (), fetch: str | None = None):
        if self._mem_conn is not None:
            with self._mem_conn:
                cur = self._mem_conn.execute(query, params)
                if fetch == "one":
                    return cur.fetchone()
                if fetch == "all":
                    return cur.fetchall()
                return cur.rowcount
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        try:
            with conn:
                cur = conn.execute(query, params)
                if fetch == "one":
                    return cur.fetchone()
                if fetch == "all":
                    return cur.fetchall()
                return cur.rowcount
        finally:
            conn.close()

    def _init_db(self) -> None:
        self._run(
            """
            CREATE TABLE IF NOT EXISTS user_memory (
                user_id TEXT NOT NULL,
                key TEXT NOT NULL,
                value_json TEXT NOT NULL,
                consent INTEGER NOT NULL,
                deleted INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, key)
            )
            """
        )

    def add_turn(self, role: str, content: str) -> None:
        self.short_term.append({"role": role, "content": content})

    def set_working(self, key: str, value: Any) -> None:
        self.working[key] = value

    def get_working(self, key: str, default: Any = None) -> Any:
        return self.working.get(key, default)

    def record_episode(self, episode: dict[str, Any]) -> None:
        self.episodic.append(episode)

    def remember(self, user_id: str, key: str, value: Any, consent: bool = False) -> None:
        if not consent:
            raise PermissionError("Explicit consent is required to persist user memory.")
        self._run(
            """
            INSERT INTO user_memory (user_id, key, value_json, consent, deleted)
            VALUES (?, ?, ?, 1, 0)
            ON CONFLICT(user_id, key) DO UPDATE SET
                value_json = excluded.value_json,
                consent = 1,
                deleted = 0
            """,
            (user_id, key, json.dumps(value)),
        )

    def recall(self, user_id: str, key: str, default: Any = None) -> Any:
        row = self._run(
            """
            SELECT value_json FROM user_memory
            WHERE user_id = ? AND key = ? AND consent = 1 AND deleted = 0
            """,
            (user_id, key),
            fetch="one",
        )
        if not row:
            return default
        return json.loads(row[0])

    def preferences(self, user_id: str) -> dict[str, Any]:
        rows = self._run(
            """
            SELECT key, value_json FROM user_memory
            WHERE user_id = ? AND consent = 1 AND deleted = 0
            """,
            (user_id,),
            fetch="all",
        )
        return {k: json.loads(v) for k, v in (rows or [])}

    def forget(self, user_id: str, key: str | None = None) -> bool:
        if key is None:
            count = self._run(
                """
                UPDATE user_memory
                SET deleted = 1, consent = 0, value_json = 'null'
                WHERE user_id = ?
                """,
                (user_id,),
            )
        else:
            count = self._run(
                """
                UPDATE user_memory
                SET deleted = 1, consent = 0, value_json = 'null'
                WHERE user_id = ? AND key = ?
                """,
                (user_id, key),
            )
        return bool(count and count > 0)

    def set_user_preference(self, key: str, value: Any, consent: bool = False) -> bool:
        if not consent:
            return False
        self.remember(self.session_id, key, value, consent=True)
        return True

    def get_user_preference(self, key: str, default: Any = None) -> Any:
        return self.recall(self.session_id, key, default=default)

    def forget_user_preference(self, key: str | None = None) -> bool:
        return self.forget(self.session_id, key)
