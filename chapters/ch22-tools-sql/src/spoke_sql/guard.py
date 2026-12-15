"""The database, not the prompt, is the security boundary."""

from __future__ import annotations
import sqlite3
import time

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}


class Blocked(Exception):
    pass


# --8<-- [start:guard]
class Guarded:
    def __init__(self, con: sqlite3.Connection):
        self.con, self.deadline = con, 0.0

    def execute(self, sql: str):
        return self.con.execute(sql)


def open_readonly(path: str) -> Guarded:
    uri = f"file:{path}?mode=ro"
    con = sqlite3.connect(uri, uri=True)  # (1) the file itself is read-only

    def authorize(action, table, column, db, trigger):  # (2) every operation
        if action == sqlite3.SQLITE_READ and (table, column) == (
            "customers",
            "email",
        ):
            return sqlite3.SQLITE_DENY  # column-level: no emails, ever
        return sqlite3.SQLITE_OK if action in ALLOWED else sqlite3.SQLITE_DENY

    con.set_authorizer(authorize)
    g = Guarded(con)
    over = lambda: time.monotonic() > g.deadline
    con.set_progress_handler(over, 10_000)  # (3) runaway queries die
    return g


def run_guarded(
    con: Guarded, sql: str, max_rows: int = 200, timeout_s: float = 2.0
):
    sql = sql.strip().rstrip(";")
    if ";" in sql:
        raise Blocked("one statement only")  # (4) no stacked statements
    con.deadline = time.monotonic() + timeout_s
    try:
        capped = f"SELECT * FROM ({sql}) LIMIT {max_rows + 1}"
        cur = con.execute(capped)  # (5) row cap
    except sqlite3.DatabaseError as e:
        raise Blocked(str(e)) from e
    rows = cur.fetchall()
    return [c[0] for c in cur.description], rows[:max_rows], len(rows) > max_rows


# --8<-- [end:guard]
