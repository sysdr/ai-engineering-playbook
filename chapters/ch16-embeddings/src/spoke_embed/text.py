"""Tiny tokenizer shared by the keyword index and the offline embedder."""
import re

WORD = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STOP = set("a an the and or of to in on for is are was be it i my me we you your our do does can "
           "with at by from as that this how what when which who will if not no".split())


def tokens(text: str) -> list[str]:
    out = []
    for w in WORD.findall(text.lower()):
        if w in STOP:
            continue
        out.append(w)
        if "-" in w:                     # "sc-dr-12" also matches "sc", "dr", "12"
            out.extend(p for p in w.split("-") if p not in STOP)
    return out
