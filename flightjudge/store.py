"""Submission history in a local SQLite file (data/history.sqlite3)."""
import json
import os
from pathlib import Path
import sqlite3
import threading
import time
from typing import Optional

from . import ROOT

# FLIGHTJUDGE_DATA lets tests use a throwaway history instead of yours.
DATA_DIR = Path(os.environ["FLIGHTJUDGE_DATA"]) if os.environ.get("FLIGHTJUDGE_DATA") else ROOT / "data"
DB_PATH = DATA_DIR / "history.sqlite3"
_lock = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    problem TEXT NOT NULL,           -- folder name, e.g. 01_abc293_e
    created REAL NOT NULL,
    mode TEXT NOT NULL,              -- full | original
    filename TEXT,
    source TEXT NOT NULL,
    verdict TEXT NOT NULL,
    passed INTEGER NOT NULL DEFAULT 0,
    total INTEGER NOT NULL DEFAULT 0,
    max_ms INTEGER NOT NULL DEFAULT 0,
    max_kb INTEGER NOT NULL DEFAULT 0,
    compile_log TEXT,
    tests TEXT,                      -- JSON list of per-test results
    failed_test TEXT,
    failure TEXT,                    -- JSON: bounded preview of the user's failing output
    revealed INTEGER NOT NULL DEFAULT 0,
    via TEXT NOT NULL DEFAULT 'ui'
);
CREATE INDEX IF NOT EXISTS idx_sub_problem ON submissions(problem, id);
"""


def _connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=30)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def save(problem: str, mode: str, filename: Optional[str], source: str, judgement: dict, via: str = "ui") -> int:
    tests = judgement.get("tests", [])
    with _lock, _connect() as con:
        cur = con.execute(
            """INSERT INTO submissions (problem, created, mode, filename, source, verdict, passed, total,
                   max_ms, max_kb, compile_log, tests, failed_test, failure, via)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (problem, time.time(), mode, filename, source, judgement["verdict"], judgement.get("passed", 0),
             judgement.get("total", 0), max([t["wall_ms"] for t in tests] or [0]),
             max([t["mem_kb"] for t in tests] or [0]), judgement.get("compile_log", ""),
             json.dumps(tests), judgement.get("failed_test"),
             json.dumps(judgement.get("failure")) if judgement.get("failure") else None, via))
        return cur.lastrowid


def _row(r: sqlite3.Row, full: bool) -> dict:
    d = {k: r[k] for k in ("id", "problem", "created", "mode", "filename", "verdict", "passed", "total",
                            "max_ms", "max_kb", "failed_test", "revealed", "via")}
    if full:
        d["source"] = r["source"]
        d["compile_log"] = r["compile_log"]
        d["tests"] = json.loads(r["tests"] or "[]")
    return d


def list_submissions(problem: Optional[str] = None, limit: int = 200) -> list:
    with _connect() as con:
        if problem:
            rows = con.execute("SELECT * FROM submissions WHERE problem=? ORDER BY id DESC LIMIT ?", (problem, limit))
        else:
            rows = con.execute("SELECT * FROM submissions ORDER BY id DESC LIMIT ?", (limit,))
        return [_row(r, False) for r in rows]


def get(sub_id: int) -> Optional[dict]:
    with _connect() as con:
        r = con.execute("SELECT * FROM submissions WHERE id=?", (sub_id,)).fetchone()
        return _row(r, True) if r else None


def failure_snapshot(sub_id: int) -> Optional[dict]:
    with _connect() as con:
        r = con.execute("SELECT problem, mode, verdict, failed_test, failure FROM submissions WHERE id=?",
                        (sub_id,)).fetchone()
        if not r:
            return None
        return {"problem": r["problem"], "mode": r["mode"], "verdict": r["verdict"],
                "failed_test": r["failed_test"], "failure": json.loads(r["failure"]) if r["failure"] else None}


def mark_revealed(sub_id: int) -> None:
    with _lock, _connect() as con:
        con.execute("UPDATE submissions SET revealed=1 WHERE id=?", (sub_id,))


def status_by_problem() -> dict:
    """{problem: {"attempts": n, "solved": bool, "solved_full": bool, "last_verdict": str}}"""
    out: dict = {}
    with _connect() as con:
        for r in con.execute("SELECT problem, mode, verdict FROM submissions ORDER BY id"):
            s = out.setdefault(r["problem"], {"attempts": 0, "solved": False, "solved_full": False,
                                               "last_verdict": None})
            s["attempts"] += 1
            s["last_verdict"] = r["verdict"]
            if r["verdict"] == "AC":
                s["solved"] = True
                if r["mode"] == "full":
                    s["solved_full"] = True
    return out
