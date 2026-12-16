"""spoke-diary: run the comparison diary, or redact a piece of text."""

from __future__ import annotations

import argparse
import os
import pathlib

from playbook import llm

from . import diary
from .personas import ANSWERS, persona_backend
from .redact import redact


def cmd_run(a):
    if a.offline:
        names = list(ANSWERS)
        with llm.use(persona_backend()):
            entries = diary.run(names)
    else:
        names = a.assistants or [os.getenv("PLAYBOOK_FAST_MODEL", "fast"), "smart"]
        entries = diary.run(names)
    diary.save(entries, pathlib.Path(a.out))
    width = max(len(n) for n in names)
    print(f"{len(diary.TASKS)} tasks x {len(names)} assistants; personal data removed before sending: "
          f"{sorted(set(k for e in entries for k in e.removed))}")
    for e in entries:
        failed = [k for k, ok in e.checks.items() if not ok]
        print(f"{e.task:8s} {e.assistant:{width}s} {'ok' if not failed else 'FAIL: ' + ', '.join(failed)}")
    for name, (p, t) in diary.scoreboard(entries).items():
        print(f"score    {name:{width}s} {p}/{t} checks")
    print(f"diary written to {a.out}; fill in the would_send column yourself")


def cmd_redact(a):
    text, found = redact(a.text)
    print(text)
    print(f"removed: {found or 'nothing'}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="spoke-diary")
    sub = p.add_subparsers(required=True)
    r = sub.add_parser("run", help="run every task against every assistant")
    r.add_argument("--offline", action="store_true", help="use three built-in personas, no keys")
    r.add_argument("--assistants", nargs="*", help="model names or aliases (default: fast smart)")
    r.add_argument("--out", default="out/diary.jsonl")
    r.set_defaults(fn=cmd_run)
    d = sub.add_parser("redact", help="show what would be removed from a piece of text")
    d.add_argument("text")
    d.set_defaults(fn=cmd_redact)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
