"""Map a posting's requirements to your evidence: proven, claimed or missing."""

from __future__ import annotations

import re

from .profile import PROFILE
from .skills import SKILLS


def read_posting(text: str) -> dict[str, list[str]]:
    parts = re.split(r"\n(?=Requirements|Nice to have)", text)
    must = next((p for p in parts if p.startswith("Requirements")), "")
    nice = next((p for p in parts if p.startswith("Nice to have")), "")
    find = lambda block: [s for s, (pat, _) in SKILLS.items() if re.search(pat, block, re.I)]
    return {"must": find(must), "nice": [s for s in find(nice) if s not in find(must)]}


# --8<-- [start:status]
def status(skill: str, profile: dict = PROFILE) -> str:
    what, link, number = profile.get(skill, ("", "", ""))
    if what and link and number:
        return "proven"                      # (1)
    if what:
        return "claimed"                     # (2)
    return "missing"


def gap_plan(posting: dict, profile: dict = PROFILE) -> list[tuple[str, str, str]]:
    rows = []
    for kind in ("must", "nice"):
        for s in posting[kind]:
            st = status(s, profile)
            todo = {"proven": "lead with it",
                    "claimed": "add a public link and one number",       # (3)
                    "missing": f"study {SKILLS[s][1]}"}[st]
            rows.append((f"{s} ({kind})", st, todo))
    order = {"missing": 0, "claimed": 1, "proven": 2}
    return sorted(rows, key=lambda r: (r[0].endswith("(nice)"), order[r[1]]))      # (4)
# --8<-- [end:status]


def readiness(posting: dict, profile: dict = PROFILE) -> float:
    must = posting["must"]
    return sum(status(s, profile) == "proven" for s in must) / len(must) if must else 0.0
