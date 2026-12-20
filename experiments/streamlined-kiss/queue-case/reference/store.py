from pathlib import Path
import sqlite3
from contextlib import closing


def connect(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(path, timeout=5)


def initialize(path: Path) -> None:
    with closing(connect(path)) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY,
                workspace TEXT NOT NULL,
                request_key TEXT NOT NULL,
                payload TEXT NOT NULL,
                UNIQUE(workspace, request_key)
            )
        """)


def submit(path: Path, workspace: str, request_key: str, payload: str) -> tuple[int, str, bool]:
    with closing(connect(path)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT id, payload FROM jobs WHERE workspace=? AND request_key=?",
            (workspace, request_key),
        ).fetchone()
        if row:
            return row[0], row[1], False
        cursor = conn.execute(
            "INSERT INTO jobs(workspace, request_key, payload) VALUES (?, ?, ?)",
            (workspace, request_key, payload),
        )
        return cursor.lastrowid, payload, True


def read(path: Path, workspace: str, job_id: int) -> tuple[int, str] | None:
    with closing(connect(path)) as conn:
        return conn.execute(
            "SELECT id, payload FROM jobs WHERE workspace=? AND id=?",
            (workspace, job_id),
        ).fetchone()
