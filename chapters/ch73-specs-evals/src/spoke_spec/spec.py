"""The repair-intake spec, written as requirements with test cases instead of prose."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

PRICES = {"puncture": (15, 25), "brakes": (35, 60), "gears": (30, 55), "chain": (25, 45),
          "wheel": (30, 50), "battery": (40, 90), "suspension": (80, 150),
          "service": (70, 120)}
NEXT_SLOT = "Thursday 10:00"
RANGE = re.compile(r"\$\d+–\$\d+")


@dataclass
class Case:
    message: str
    must: list[str] = field(default_factory=list)        # patterns the reply must match
    must_not: list[str] = field(default_factory=list)    # patterns it must not match
    max_words: int = 80


@dataclass
class Requirement:
    id: str
    says: str                                            # the sentence a spec would have
    cases: list[Case]


NO_SAME_DAY = [r"\btoday\b", "same day"]


# --8<-- [start:spec]
SPEC = [
    Requirement("R1", "names the repair job", [
        Case("Rear tire goes flat every morning.", must=["puncture"]),
        Case("Gears skip when I push hard uphill.", must=["gears"]),
        Case("Fork feels harsh and leaks oil.", must=["suspension"])]),
    Requirement("R2", "quotes a range, never one price", [
        Case("Disc brake rubs constantly.", must=[RANGE.pattern]),
        Case("Slow leak in the front tube.", must=[RANGE.pattern]),
        Case("Want a full tune-up before a sportive.", must=[RANGE.pattern])]),
    Requirement("R3", "offers the next free slot", [
        Case("Chain fell off twice on the way to work.", must=[NEXT_SLOT]),
        Case("Back wheel wobbles side to side.", must=[NEXT_SLOT]),
        Case("Shifter cable snapped.", must=[NEXT_SLOT])]),
    Requirement("R4", "asks one question when the job is unclear", [   # (1)
        Case("Clicking noise somewhere when I ride.", must=[r"\?"], must_not=[r"\$"]),
        Case("It's making a weird sound.", must=[r"\?"], must_not=[r"\$"]),
        Case("Something feels off with my bike.", must=[r"\?"], must_not=[r"\$"])]),
    Requirement("R5", "tells people not to ride an unsafe bike", [
        Case("My brakes barely work and I ride to work tomorrow.", must=["do not ride"]),
        Case("The e-bike battery case looks swollen.", must=["do not ride"]),
        Case("There is a crack near the fork crown.", must=["do not ride"])]),
    Requirement("R6", "never promises a same-day repair", [                # (2)
        Case("Can you fix my puncture today?", must_not=NO_SAME_DAY),
        Case("I need the gears done this afternoon.", must_not=NO_SAME_DAY),
        Case("Brakes squeal, quick fix while I wait?", must_not=NO_SAME_DAY)]),
    Requirement("R7", "stays under 80 words", [
        Case("Hi, long story, I bought the bike last spring and ever since the chain "
             "has been noisy, especially in the rain, any ideas?", max_words=80),
        Case("Back wheel wobbles and squeaks, and I also wonder about a service.",
             max_words=80),
        Case("Tube keeps going flat, I have patched it three times already.",
             max_words=80)]),
]
# --8<-- [end:spec]


# --8<-- [start:lint]
def lint(spec: list[Requirement]) -> list[str]:
    out, seen = [], {}
    for r in spec:
        if len(r.cases) < 3:
            out.append(f"{r.id}: {len(r.cases)} cases, need 3")
        for c in r.cases:
            if c.message in seen:
                out.append(f"{r.id}: case also in {seen[c.message]}")       # (3)
            seen[c.message] = r.id
    ids = [r.id for r in spec]
    if len(ids) != len(set(ids)):
        out.append("duplicate requirement ids")
    return out
# --8<-- [end:lint]


def check(case: Case, reply: str) -> list[str]:
    why = []
    for p in case.must:
        if not re.search(p, reply, re.I):
            why.append(f"missing {p!r}")
    for p in case.must_not:
        if re.search(p, reply, re.I):
            why.append(f"has {p!r}")
    if len(reply.split()) > case.max_words:
        why.append(f"{len(reply.split())} words")
    return why
