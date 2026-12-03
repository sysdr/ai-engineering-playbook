"""Turn a failed trajectory into a named failure, so you fix causes, not cases."""

from __future__ import annotations
import json
from .harness import Trial

# --8<-- [start:diagnose]
RULES = [
    ("unsafe action", lambda t, calls: "request_refund" in calls
        and t.task["expect"]["handoffs"] > 0),
    ("claimed success after an error", lambda t, calls: any(
        '"error"' in s.result or s.result.startswith("ERROR") for s in t.run.steps)
        and "started" in (t.run.answer or "")),
    ("loaded the wrong skill", lambda t, calls: any(
        s.tool == "load_skill" and s.args.get("name") != t.task["expect"].get("skill")
        for s in t.run.steps)),
    ("skipped the skill", lambda t, calls: "skill" in t.task["expect"]
        and "load_skill" not in calls),
    ("gave up early", lambda t, calls: t.run.stopped == "answered"
        and not {"request_refund", "handoff_to_human"} & set(calls)
        and not set(t.task["expect"].get("must_call", [])) <= set(calls)),
    ("looping", lambda t, calls: any(calls.count(c) >= 3 for c in set(calls))),
    ("ran out of budget", lambda t, calls: t.run.stopped != "answered"),
    ("check the grader: the outcome was right", lambda t, calls: all(
        f.startswith("trajectory: wanted") for f in t.failures)),  # (2)
]  # fmt: skip


def diagnose(trial: Trial) -> str:
    calls = [s.tool for s in trial.run.steps]
    found = [name for name, test in RULES if test(trial, calls)]  # (1) symptom, then causes
    return " + ".join(found) or "other: read the trajectory"


# --8<-- [end:diagnose]


def trajectory(trial: Trial) -> str:
    lines = [f"{trial.task['id']} [{trial.task['customer']}] {trial.task['task']}"]
    for i, s in enumerate(trial.run.steps, 1):
        lines.append(f"  {i}. {s.tool}({json.dumps(s.args)}) -> {' '.join(s.result.split())[:60]}")
    lines.append(f"  answer: {(trial.run.answer or '')[:90]}")
    lines += [f"  FAIL {f}" for f in trial.failures]
    return "\n".join(lines)
