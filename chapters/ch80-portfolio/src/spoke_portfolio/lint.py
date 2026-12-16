"""Check each project the way a hiring manager reads it: in thirty seconds."""

from __future__ import annotations

import re

from .manifest import Project


# --8<-- [start:lint]
def lint(p: Project) -> list[str]:
    problems = []
    if len(p.problem.split()) > 20:
        problems.append("problem longer than one sentence a stranger can read")   # (1)
    if not re.search(r"\d", p.number):
        problems.append("no measured number")
    if not p.run.startswith(("uv run", "python", "make", "docker")):
        problems.append("no one-line command to reproduce the number")             # (2)
    if not p.demo:
        problems.append("no demo link or recording")
    if not p.limitation:
        problems.append("no stated limitation")                                    # (3)
    if not p.repo.startswith(("github.com/", "gitlab.com/", "huggingface.co/")):
        problems.append("repo is not a public link")
    return problems


def feature(projects: list[Project], wanted: list[str], n: int = 3) -> list[Project]:
    ready = [p for p in projects if not lint(p)]
    fit = lambda p: len(set(p.skills) & set(wanted))                               # (4)
    return sorted(ready, key=fit, reverse=True)[:n]
# --8<-- [end:lint]
