from __future__ import annotations
import sqlite3, time
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
  id INTEGER PRIMARY KEY, serial TEXT, platform TEXT,
  started TEXT, ended TEXT, outcome TEXT, final_state TEXT);
CREATE TABLE IF NOT EXISTS facts (run_id INTEGER, key TEXT, value TEXT, ts TEXT);
CREATE TABLE IF NOT EXISTS attempts (run_id INTEGER, candidate TEXT, ts TEXT, result TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS ux_attempt ON attempts(run_id, candidate);
CREATE TABLE IF NOT EXISTS transcript (run_id INTEGER, ts TEXT, level TEXT, msg TEXT);
"""


class Ledger:
    def __init__(self, path: str = "unlockd.sqlite3"):
        self.path = path
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)

    @contextmanager
    def tx(self):
        self.db.execute("BEGIN")
        try:
            yield self.db
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def open_run(self, serial: str, platform: str) -> int:
        with self.tx() as db:
            cur = db.execute(
                "INSERT INTO runs(serial,platform,started) VALUES(?,?,?)",
                (serial, platform, time.strftime("%Y-%m-%dT%H:%M:%S")))
            return cur.lastrowid

    def close_run(self, run_id: int, outcome: str, state: str) -> None:
        with self.tx() as db:
            db.execute("UPDATE runs SET ended=?, outcome=?, final_state=? WHERE id=?",
                       (time.strftime("%Y-%m-%dT%H:%M:%S"), outcome, state, run_id))

    def fact(self, run_id: int, key: str, value) -> None:
        with self.tx() as db:
            db.execute("INSERT INTO facts VALUES(?,?,?,?)",
                       (run_id, key, str(value), time.strftime("%H:%M:%S")))

    def log(self, run_id: int, level: str, msg: str) -> None:
        with self.tx() as db:
            db.execute("INSERT INTO transcript VALUES(?,?,?,?)",
                       (run_id, time.strftime("%H:%M:%S"), level, msg))

    def record_attempt(self, run_id: int, candidate: str, result: str) -> None:
        with self.tx() as db:
            db.execute("INSERT OR IGNORE INTO attempts VALUES(?,?,?,?)",
                       (run_id, candidate, time.strftime("%H:%M:%S"), result))

    def tried(self, run_id: int) -> set[str]:
        rows = self.db.execute("SELECT candidate FROM attempts WHERE run_id=?", (run_id,))
        return {r["candidate"] for r in rows}

    def consecutive_failures(self, run_id: int) -> int:
        n = 0
        for r in self.db.execute(
                "SELECT result FROM attempts WHERE run_id=? ORDER BY rowid DESC", (run_id,)):
            if r["result"] == "fail":
                n += 1
            else:
                break
        return n

    def last_unfinished_run(self) -> int | None:
        r = self.db.execute(
            "SELECT id FROM runs WHERE ended IS NULL ORDER BY id DESC LIMIT 1").fetchone()
        return r["id"] if r else None

    def integrity_check(self) -> bool:
        try:
            return self.db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        except sqlite3.DatabaseError:
            return False

    def transcript(self, run_id: int):
        return self.db.execute(
            "SELECT ts,level,msg FROM transcript WHERE run_id=? ORDER BY rowid", (run_id,))