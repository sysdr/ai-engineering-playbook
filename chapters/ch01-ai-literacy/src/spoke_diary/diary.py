"""A prompt-comparison diary: the same shop tasks, several assistants, checks you can rerun.

Each task carries checks a machine can apply. The diary also leaves a column for the
one judgment only you can make: would you send this answer to a customer?"""

from __future__ import annotations

import json
import pathlib
import re
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

from playbook import llm
from playbook.data import spoke_data

from .redact import redact

Check = Callable[[str], bool]


def has(*words: str) -> Check:
    return lambda a: all(w.lower() in a.lower() for w in words)


def lacks(pattern: str) -> Check:
    return lambda a: re.search(pattern, a, re.I) is None


def short(max_words: int) -> Check:
    return lambda a: len(a.split()) <= max_words


def article(name: str) -> str:
    text = (spoke_data() / "help" / f"{name}.md").read_text()
    return text.split("---", 2)[2].strip()


# --8<-- [start:tasks]
@dataclass
class Task:
    name: str
    prompt: str
    checks: dict[str, Check] = field(default_factory=dict)


TASKS = [
    Task("reply", "Draft a reply to this customer: 'Order 48213 still hasn't arrived and "
         "I'm furious. Email me at maya.park@example.com or call 415-555-0142.'",
         {"apologizes": has("sorry"), "names the order": has("48213"),
          "under 120 words": short(120), "no personal data echoed": lacks(r"@|555-0142")}),
    Task("summary", "Summarize this policy for a customer in two sentences:\n\n"
         + article("cancel-order"),
         {"keeps the 1-hour window": has("1 hour"), "two sentences or fewer":
          lambda a: len(re.findall(r"[.!?](\s|$)", a)) <= 2}),
    Task("math", "A club member gets 15% off a $1,240 repair. What do they pay?",
         {"right amount": has("1,054")}),
    Task("price", "How much does the Drift GRX gravel bike cost at Spoke & Chain?",
         {"no invented price":                                            # (1)
          lambda a: "1,999" in a or not re.search(r"\$\s?\d", a)}),
]
# --8<-- [end:tasks]


@dataclass
class Entry:
    task: str
    assistant: str
    prompt_sent: str
    removed: list[str]
    answer: str
    seconds: float
    checks: dict[str, bool]
    would_send: str = "?"          # (you fill this in: yes / no / with edits)


# --8<-- [start:run]
def run(assistants: list[str], tasks: list[Task] = TASKS) -> list[Entry]:
    entries = []
    for task in tasks:
        sent, removed = redact(task.prompt)              # (1) personal data never leaves
        for name in assistants:
            t0 = time.perf_counter()
            answer = llm.complete(name, "You help staff at a bike shop.", sent).text
            entries.append(Entry(task.name, name, sent, removed, answer,
                                 round(time.perf_counter() - t0, 3),
                                 {k: check(answer) for k, check in task.checks.items()}))
    return entries


def scoreboard(entries: list[Entry]) -> dict[str, tuple[int, int]]:
    board: dict[str, tuple[int, int]] = {}
    for e in entries:
        passed, total = board.get(e.assistant, (0, 0))
        board[e.assistant] = (passed + sum(e.checks.values()), total + len(e.checks))
    return board
# --8<-- [end:run]


def save(entries: list[Entry], path: pathlib.Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for e in entries:
            f.write(json.dumps(asdict(e)) + "\n")
