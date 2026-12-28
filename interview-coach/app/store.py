"""Saves practice answers in SQLite on your own disk."""
import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(os.getenv("COACH_DB", Path(__file__).resolve().parent.parent / "data" / "coach.db"))


def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE IF NOT EXISTS answers(id INTEGER PRIMARY KEY, "
                "at TEXT DEFAULT CURRENT_TIMESTAMP, question TEXT, answer TEXT, "
                "feedback TEXT, delivery TEXT)")
    return con


def save(question, answer, feedback, delivery):
    with closing(_connect()) as con, con:
        con.execute("INSERT INTO answers(question, answer, feedback, delivery) VALUES(?,?,?,?)",
                    (question, answer, feedback, json.dumps(delivery)))


def history(limit=20):
    with closing(_connect()) as con:
        rows = con.execute("SELECT * FROM answers ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [{**dict(r), "delivery": json.loads(r["delivery"])} for r in rows]


def clear():
    with closing(_connect()) as con, con:
        con.execute("DELETE FROM answers")
