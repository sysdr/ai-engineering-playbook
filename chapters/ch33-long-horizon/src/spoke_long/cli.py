"""`spoke-long compare` clears the same 30-email backlog with four strategies."""

from __future__ import annotations
import argparse
import tempfile
import pathlib
from contextlib import nullcontext
from playbook import llm
from .desk import LATE, Desk
from .long import Strategy, run_session
from .standin import long_standin

STRATEGIES = [
    Strategy("none"),
    Strategy("clear", clear_keep=3),
    Strategy("compact", compact_at=0.7),
    Strategy("clear+notes", clear_keep=3, notes=True),
]
TASK = "Clear the support backlog."


def run(strategy: Strategy, retriever, session_turns: int = 200, window: int = 8000):
    """Run sessions until the backlog is empty; each session starts fresh."""
    desk = Desk(notes=pathlib.Path(tempfile.mkdtemp()) / "NOTES.md")
    tools = desk.tools(retriever, with_notes=strategy.notes)
    sessions = []
    for _ in range(6):
        st = run_session(TASK, tools, strategy, notes=desk.read_notes(),
                         window=window, max_turns=session_turns)  # fmt: skip
        sessions.append(st)
        if st.stopped != "turn_budget":
            break
    right = sum("45 days" in desk.replies.get(t, "") for t, _ in LATE)
    return desk, sessions, right


def table(retriever, session_turns: int):
    print(f"{'strategy':13}{'answered':>9}{'sessions':>9}{'stopped':>18}{'peak ctx':>9}"
          f"{'tokens':>8}{'memo used':>10}")  # fmt: skip
    for s in STRATEGIES:
        desk, sessions, right = run(s, retriever, session_turns)
        print(f"{s.name:13}{len(desk.replies):>6}/30{len(sessions):>9}{sessions[-1].stopped:>18}"
              f"{max(x.peak for x in sessions):>9}{sum(x.tokens for x in sessions):>8}"
              f"{right:>8}/2")  # fmt: skip


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-long")
    ap.add_argument("cmd", choices=["compare"])
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args(argv)
    from spoke_rag.cli import build

    r = build()
    with nullcontext() if a.live else llm.use(llm.FakeLLM(long_standin)):
        print("A. one session, 8,000-token window")
        table(r, 200)
        print("\nB. sessions end every 40 turns (a timeout, a deploy, a new day)")
        table(r, 40)
