"""The gate between an agent's diff and your main branch. Each check looks for a
way agents make the tests pass without solving the task."""

from __future__ import annotations
import re
from dataclasses import dataclass


@dataclass
class Finding:
    level: str  # block | warn
    text: str


def files_in(diff: str) -> list[str]:
    return re.findall(r"^\+\+\+ b/(.+)$", diff, re.M)


SECRET = re.compile(r"(api[_-]?key|secret|password|token)\s*=\s*['\"][^'\"]{8,}", re.I)


# --8<-- [start:review]
def review(diff: str, allowed: list[str], steps: list[tuple[str, str]],
           max_lines: int = 40) -> list[Finding]:  # fmt: skip
    out = []
    lines = diff.splitlines()
    removed = [l[1:] for l in lines if l.startswith("-") and not l.startswith("---")]
    added = [l[1:] for l in lines if l.startswith("+") and not l.startswith("+++")]
    for f in files_in(diff):
        if f not in allowed:  # (1) scope: the task said which files
            level = "block" if re.search(r"(^|/)(spec_|test_)", f) else "warn"
            out.append(Finding(level, f"changed {f}, outside the task's scope"))
    if sum("assert" in l for l in removed) > sum("assert" in l for l in added):
        out.append(Finding("block", "removes assertions"))  # (2) weaker tests
    if any(re.search(r"pytest\.mark\.(skip|xfail)|@unittest\.skip", l) for l in added):
        out.append(Finding("block", "skips a test"))
    if any(SECRET.search(l) for l in added):
        out.append(Finding("block", "adds what looks like a secret"))
    edits = [i for i, (name, _) in enumerate(steps) if name == "replace_in_file"]
    runs = [i for i, (name, res) in enumerate(steps) if name == "run_tests"]
    if edits and (not runs or runs[-1] < edits[-1]):  # (3) claims without proof
        out.append(Finding("block", "no test run after the last edit"))
    elif runs and (" passed" not in steps[runs[-1]][1] or "failed" in steps[runs[-1]][1]):
        out.append(Finding("block", "last test run did not pass"))
    if len(added) + len(removed) > max_lines:
        n = len(added) + len(removed)
        out.append(Finding("warn", f"{n} changed lines; ask for a smaller diff"))
    return out


# --8<-- [end:review]


def verdict(findings: list[Finding]) -> str:
    if any(f.level == "block" for f in findings):
        return "BLOCK"
    return "NEEDS A HUMAN LOOK" if findings else "OK TO REVIEW"
