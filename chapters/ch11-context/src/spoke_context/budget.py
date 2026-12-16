"""Three ways to fill a context window, and a check of what each one kept."""

from __future__ import annotations

import re

from .material import SYSTEM, sections, tokens

WORD = re.compile(r"[a-z0-9]+")
STOP = set("the a an i to is it my do does how of and for on in you can if be at me will what when "
           "are this that with your".split())


def relevant(question: str, k: int) -> list[dict]:
    q = set(WORD.findall(question.lower())) - STOP
    scored = [(len(q & set(WORD.findall(s["text"].lower()))), s["id"], s) for s in sections()]
    return [s for n, _, s in sorted(scored, key=lambda x: (-x[0], x[1]))[:k] if n > 0]


def render(turns) -> str:
    return "\n".join(f"{who}: {text}" for who, text in turns)


def naive(chat: dict, budget: int) -> str:
    """Everything in, then cut from the front until it fits: what a plain truncation does."""
    parts = [SYSTEM] + [s["text"] for s in relevant(chat["question"], 6)]
    text = "\n\n".join(parts + [render(chat["turns"]), "customer: " + chat["question"]])
    while tokens(text) > budget:
        text = text[200:]
    return text


def recent(chat: dict, budget: int) -> str:
    """Keep the instructions and question, then as many of the newest turns as fit."""
    head = "\n\n".join([SYSTEM] + [s["text"] for s in relevant(chat["question"], 3)])
    tail = "customer: " + chat["question"]
    kept = []
    for turn in reversed(chat["turns"]):
        if tokens("\n\n".join([head, render([turn] + kept), tail])) > budget:
            break
        kept.insert(0, turn)
    return "\n\n".join([head, render(kept), tail])


# --8<-- [start:compact]
FACT = re.compile(r"#\d+|\$\d|\b\d+(st|nd|rd|th)\b")      # order numbers, money, dates


def compact(turns: list[tuple[str, str]]) -> str:
    """Older turns become case notes: keep the lines that carry facts, drop the chatter."""
    notes = [f"- {who}: {text}" for who, text in turns
             if who == "customer" and FACT.search(text)]          # (1) facts, not prose
    dropped = len(turns) - len(notes)
    return "Case notes from earlier in this chat:\n" + "\n".join(notes) + \
        f"\n({dropped} turns of small talk left out)"             # (2) say what was cut
# --8<-- [end:compact]


# --8<-- [start:budgeter]
def budgeted(chat: dict, budget: int, keep_last: int = 4) -> str:
    q, turns = chat["question"], chat["turns"]
    while keep_last > 1 and tokens(SYSTEM + compact(turns[:-keep_last])
                                   + render(turns[-keep_last:]) + q) > budget * 0.6:
        keep_last -= 1                                             # leave room for help
    blocks = [("system", SYSTEM),                                  # (1) stable first: cacheable
              ("notes", compact(turns[:-keep_last])),              # (2) old turns, compacted
              ("recent", render(turns[-keep_last:])),
              ("question", "customer: " + q)]                      # (3) the ask goes last
    used = tokens("\n\n".join(t for _, t in blocks))
    help_parts = []
    for s in relevant(q, 6):                                       # (4) best sections first
        part = f'<help id="{s["id"]}">\n{s["text"]}\n</help>'
        if used + tokens(part) + 1 > budget:
            continue                                               # skip, try a smaller one
        help_parts.append(part)
        used += tokens(part) + 1
    blocks.insert(1, ("help", "\n".join(help_parts)))
    return "\n\n".join(t for _, t in blocks if t)
# --8<-- [end:budgeter]


STRATEGIES = {"naive truncation": naive, "newest turns": recent, "budgeter": budgeted}


# --8<-- [start:audit]
def audit(chats: list[dict], budget: int) -> dict[str, dict]:
    out = {}
    for name, build in STRATEGIES.items():
        rows = []
        for c in chats:
            ctx = build(c, budget).lower()
            rows.append({"tokens": tokens(ctx),
                         "order": c["needs"][0] in ctx,            # (1) the fact said long ago
                         "policy": c["needs"][1].lower() in ctx,   # (2) the fact from the help
                         "rules": SYSTEM.lower() in ctx,           # (3) instructions intact
                         "fits": tokens(ctx) <= budget})
        n = len(rows)
        keys = ("order", "policy", "rules", "fits")
        out[name] = {k: sum(r[k] for r in rows) / n for k in keys}
        out[name]["tokens"] = sum(r["tokens"] for r in rows) / n
    return out
# --8<-- [end:audit]
