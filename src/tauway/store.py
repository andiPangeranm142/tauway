"""Persistent replay store.

The in-process NonceStore forgets everything on restart, which reopens the
freshness window to replayed requests. This SQLite store keeps accepted
nonces on disk so a restarted miner still rejects them. Standard library
only, one file, safe to share between processes on the same host.
"""
import sqlite3
import threading
import time


class SqliteNonceStore:
    def __init__(self, path: str, window_seconds: float = 3600.0):
        self.path = path
        self.window = window_seconds
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS nonces "
            "(hotkey TEXT NOT NULL, nonce INTEGER NOT NULL, seen REAL NOT NULL, "
            "PRIMARY KEY (hotkey, nonce))")
        self._conn.commit()

    def check_and_add(self, hotkey: str, nonce: int) -> bool:
        now = time.time()
        with self._lock:
            self._conn.execute(
                "DELETE FROM nonces WHERE seen < ?", (now - self.window,))
            cursor = self._conn.execute(
                "INSERT OR IGNORE INTO nonces (hotkey, nonce, seen) "
                "VALUES (?, ?, ?)", (hotkey, nonce, now))
            self._conn.commit()
            return cursor.rowcount == 1

    def close(self) -> None:
        with self._lock:
            self._conn.close()
