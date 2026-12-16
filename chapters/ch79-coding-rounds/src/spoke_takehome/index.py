"""BM25 over the help articles, in plain Python: no services, no downloads."""

from __future__ import annotations

import math
import pathlib
import re
from collections import Counter

HELP = pathlib.Path(__file__).resolve().parents[4] / "data" / "spoke" / "help"
STOP = set("a an the i my me is are do does to of in on for and or it can you your how what with "
           "at be if this that i'm im dont don't when was have has get".split())


def stem(w: str) -> str:
    """Crude suffix stripping: returns -> return, shifting -> shift. Good enough for 46 articles."""
    for suffix in ("ing", "ed", "es", "s"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            return w[: -len(suffix)]
    return w


def tokens(text: str, stemming: bool = True) -> list[str]:
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [stem(w) for w in words] if stemming else words


def load(folder: pathlib.Path = HELP, audience: str = "public") -> dict[str, str]:
    """Customers must never see staff-only articles, so they are not even indexed."""
    docs = {}
    for f in sorted(folder.glob("*.md")):
        _, front, body = f.read_text().split("---", 2)
        meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
        if audience and meta.get("audience") != audience:
            continue
        docs[meta["id"]] = meta["title"] + "\n" + body.strip()
    return docs


# --8<-- [start:bm25]
class BM25:
    def __init__(self, docs: dict[str, str], k1=1.2, b=0.75, stemming=True):
        self.ids, self.stemming = list(docs), stemming
        self.tf = [Counter(tokens(t, stemming)) for t in docs.values()]
        self.len = [sum(c.values()) for c in self.tf]
        self.avg = sum(self.len) / len(self.len)
        df = Counter(w for c in self.tf for w in c)
        n = len(self.ids)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}  # (1)
        self.k1, self.b = k1, b

    def search(self, query: str, k: int = 3) -> list[tuple[str, float]]:
        q = tokens(query, self.stemming)
        scores = []
        for doc_id, tf, n in zip(self.ids, self.tf, self.len):
            norm = self.k1 * (1 - self.b + self.b * n / self.avg)               # (2)
            s = sum(self.idf.get(w, 0) * tf[w] * (self.k1 + 1) / (tf[w] + norm)
                    for w in q if w in tf)
            scores.append((doc_id, s))
        return sorted(scores, key=lambda x: -x[1])[:k]
# --8<-- [end:bm25]
