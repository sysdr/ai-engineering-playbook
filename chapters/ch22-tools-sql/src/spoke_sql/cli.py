"""`spoke-sql eval` scores execution accuracy; `spoke-sql ask "..."` answers one question."""
from __future__ import annotations
import argparse
from playbook.data import spoke_data
from .evaluate import execution_accuracy, load_sql_questions
from .generate import schema_text, to_sql
from .guard import Blocked, open_readonly, run_guarded


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-sql")
    ap.add_argument("cmd", choices=["eval", "ask"])
    ap.add_argument("question", nargs="?")
    ap.add_argument("--model", default="smart")
    a = ap.parse_args(argv)
    con = open_readonly(str(spoke_data() / "spoke.db"))
    schema = schema_text(str(spoke_data() / "spoke.db"))
    if a.cmd == "ask":
        sql = to_sql(a.question, schema, a.model)
        print(sql)
        try:
            cols, rows, more = run_guarded(con, sql)
            print(cols); [print(r) for r in rows[:20]]
        except Blocked as e:
            print("BLOCKED:", e)
        return
    qs = load_sql_questions()
    ok = 0
    for q in qs:
        hit = execution_accuracy(con, q["sql"], to_sql(q["question"], schema, a.model))
        ok += hit
        print(("PASS " if hit else "FAIL ") + q["question"])
    print(f"execution accuracy {ok}/{len(qs)} = {ok / len(qs):.0%}  (pass bar 85%)")
