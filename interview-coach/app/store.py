"""Accounts, sessions and saved answers.
SQLite by default; PostgreSQL when DATABASE_URL is set."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from . import config

DB = Path(os.getenv("COACH_DB", Path(__file__).resolve().parent.parent / "data" / "coach.db"))
URL = os.getenv("DATABASE_URL", "")
_ready = set()


def _run(sql, args=(), fetch=False):
    """Run one statement in its own transaction. Write placeholders as ?."""
    if URL:
        import psycopg
        from psycopg.rows import dict_row
        with psycopg.connect(URL, row_factory=dict_row) as con:
            cur = con.execute(sql.replace("?", "%s"), args)
            return cur.fetchall() if fetch else cur.rowcount
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB, timeout=10)) as con, con:
        con.row_factory = sqlite3.Row
        cur = con.execute(sql, args)
        return [dict(r) for r in cur.fetchall()] if fetch else cur.rowcount


def init():
    key = URL or str(DB)
    if key in _ready:
        return
    serial = "BIGSERIAL PRIMARY KEY" if URL else "INTEGER PRIMARY KEY"
    _run("CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt TEXT, hash TEXT)")
    _run("CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, name TEXT, expires BIGINT)")
    _run(f"CREATE TABLE IF NOT EXISTS practice(id {serial}, name TEXT, at BIGINT, "
         "question TEXT, answer TEXT, feedback TEXT, details TEXT)")
    _ready.add(key)


def _hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1).hex()


def add_user(name, password):
    """Create an account, or reset its password and sign it out."""
    if len(password) < 10:
        raise ValueError("Use at least 10 characters")
    init()
    salt = secrets.token_hex(16)
    _run("INSERT INTO users(name, salt, hash) VALUES(?,?,?) ON CONFLICT(name) "
         "DO UPDATE SET salt=excluded.salt, hash=excluded.hash", (name, salt, _hash(password, salt)))
    _run("DELETE FROM sessions WHERE name=?", (name,))


def login(name, password):
    """Return a new session token, or None."""
    init()
    rows = _run("SELECT salt, hash FROM users WHERE name=?", (name,), fetch=True)
    salt = rows[0]["salt"] if rows else "00" * 16
    found = _hash(password, salt)  # always hash, so timing doesn't reveal usernames
    if not rows or not hmac.compare_digest(found, rows[0]["hash"]):
        return None
    token = secrets.token_urlsafe(32)
    _run("DELETE FROM sessions WHERE expires < ?", (int(time.time()),))
    _run("INSERT INTO sessions(token, name, expires) VALUES(?,?,?)",
         (_digest(token), name, int(time.time()) + config.SESSION_HOURS * 3600))
    return token


def _digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def user_for(token):
    init()
    rows = _run("SELECT name FROM sessions WHERE token=? AND expires > ?",
                (_digest(token), int(time.time())), fetch=True)
    return rows[0]["name"] if rows else None


def logout(token):
    init()
    _run("DELETE FROM sessions WHERE token=?", (_digest(token),))


def purge():
    init()
    _run("DELETE FROM practice WHERE at < ?",
         (int(time.time()) - config.RETENTION_DAYS * 86400,))


def save(name, question, answer, feedback, details):
    purge()
    _run("INSERT INTO practice(name, at, question, answer, feedback, details) "
         "VALUES(?,?,?,?,?,?)",
         (name, int(time.time()), question, answer, feedback, json.dumps(details)))


def history(name, limit=20):
    purge()
    rows = _run("SELECT at, question, answer, feedback, details FROM practice "
                "WHERE name=? ORDER BY id DESC LIMIT ?", (name, limit), fetch=True)
    return [{**r, "details": json.loads(r["details"])} for r in rows]


def clear(name):
    init()
    _run("DELETE FROM practice WHERE name=?", (name,))
