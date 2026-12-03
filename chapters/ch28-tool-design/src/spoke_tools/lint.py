"""A linter for tool definitions: the review comments a senior engineer would leave."""

from __future__ import annotations
import itertools
import re
from spoke_embed.text import tokens

VERB_NOUN = re.compile(r"^[a-z]+(_[a-z]+)+$")


# --8<-- [start:lint]
def lint(tools: dict) -> list[str]:
    issues = []
    for name, (desc, params) in tools.items():
        if not VERB_NOUN.match(name):
            issues.append(f"{name}: name should be words_with_underscores")
        if len(desc.split()) < 12:  # (1) a description is a prompt
            issues.append(f"{name}: description too short to choose by")
        if "use" not in desc.lower():
            issues.append(f"{name}: say when to use it")
        for p, kind in params.items():
            if p in {"q", "id", "order", "name"}:  # (2) ambiguous names
                issues.append(f"{name}: parameter '{p}' is ambiguous")
            if kind == "string" and p in {"action", "type", "status"}:
                issues.append(f"{name}: '{p}' should be an enum")
    for (a, (da, _)), (b, (db, _)) in itertools.combinations(tools.items(), 2):
        wa = set(tokens(a.replace("_", " ") + " " + da))
        wb = set(tokens(b.replace("_", " ") + " " + db))
        if wa and wb and len(wa & wb) / len(wa | wb) > 0.4:  # (3) overlap
            issues.append(f"{a} / {b}: overlapping, a model will guess")
    return issues


# --8<-- [end:lint]
