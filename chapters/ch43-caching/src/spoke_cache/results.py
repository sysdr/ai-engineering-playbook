"""Answer caches: exact and semantic. Both skip the model entirely, so both
can serve a wrong or out-of-date answer if the key leaves something out."""

from __future__ import annotations
import re
import numpy as np
from spoke_embed.corpus import load_corpus
from spoke_embed.embedders import LsaEmbedder

PERSONAL = re.compile(r"\border\s*#?\d+|\b(my|me|mine|I'm)\b", re.I)


def normalize(q: str) -> str:
    return " ".join(re.sub(r"[^\w\s]", " ", q.lower()).split())


# --8<-- [start:semantic]
class AnswerCache:
    """Keyed by the question AND the version of every document the answer
    used, so a policy change makes old answers unreachable at once."""

    def __init__(self, embedder, threshold: float | None = None):
        self.embedder, self.threshold = embedder, threshold  # None = exact only
        self.keys, self.vecs, self.answers = [], [], []

    def cacheable(self, question: str) -> bool:
        return not PERSONAL.search(question)  # (1) never cache anything about one person

    def get(self, question: str, doc_versions: str) -> str | None:
        if not self.cacheable(question):
            return None
        q = normalize(question)
        for (k, v), a in zip(self.keys, self.answers):
            if k == q and v == doc_versions:
                return a
        if self.threshold is None or not self.vecs:
            return None
        sims = np.array(self.vecs) @ self.embedder.embed([q])[0]
        best = int(np.argmax(sims))
        if sims[best] >= self.threshold and self.keys[best][1] == doc_versions:  # (2) same docs
            return self.answers[best]
        return None

    def put(self, question: str, doc_versions: str, answer: str) -> None:
        if self.cacheable(question):
            q = normalize(question)
            self.keys.append((q, doc_versions))
            self.vecs.append(self.embedder.embed([q])[0])
            self.answers.append(answer)
# --8<-- [end:semantic]


def embedder() -> LsaEmbedder:
    docs = load_corpus()
    return LsaEmbedder().fit([d.title + " " + d.text for d in docs])


# Labeled question pairs: (cached question, new question, same answer?)
PAIRS = [
    ("How long do I have to return a bike?", "What is the return window for bikes?", True),
    ("How long do I have to return a bike?", "How many days to send back a bike?", True),
    ("How long do I have to return a bike?", "Can I return a bike after 30 days?", True),
    ("Do you ship to Alaska?", "Can you ship to Alaska?", True),
    ("Do you ship to Alaska?", "Do you deliver to Alaska?", True),
    ("How much is express shipping?", "What does express delivery cost?", True),
    ("Can I pick up in store?", "Is in-store pickup available?", True),
    ("How do I change the email on an account?", "Changing the email on an account", True),
    ("Is a bent derailleur hanger covered by warranty?", "Does the warranty cover a bent hanger?", True),
    ("What's the battery range of the Volt 500?", "How far does the Volt 500 go on one charge?", True),
    ("How long do I have to return a bike?", "How long do I have to return a helmet?", False),
    ("How long do I have to return a bike?", "How long do I have to return an e-bike?", False),
    ("Do you ship to Alaska?", "Do you ship to Canada?", False),
    ("How much is express shipping?", "How much is standard shipping?", False),
    ("What's the battery range of the Volt 500?", "What's the battery range of the Volt 300?", False),
    ("Does the Ridge 2 run small?", "Does the Ridge 1 run small?", False),
    ("Is a bent derailleur hanger covered by warranty?", "Is a cracked frame covered by warranty?", False),
    ("Can I pick up in store?", "Can I return in store?", False),
    ("Where is order 140?", "Where is order 141?", False),
    ("Please refund order 140", "Please refund order 141", False),
]


def sweep(emb, thresholds=(0.99, 0.95, 0.90, 0.85, 0.80)) -> list[tuple]:
    rows = []
    for th in thresholds:
        hits = wrong = 0
        for cached, new, same in PAIRS:
            c = AnswerCache(emb, th)
            c.put(cached, "v1", "A")
            got = c.get(new, "v1") is not None
            hits += got and same
            wrong += got and not same
        rows.append((th, hits, sum(s for *_, s in PAIRS), wrong, sum(not s for *_, s in PAIRS)))
    return rows


def staleness(ttl_h: float, hours: int = 168, change_h: float = 82.5, per_hour: int = 5) -> dict:
    """The returns policy changes at 10:30 on day 4. Count stale answers served
    by a cache keyed on the question only, and by one keyed on doc versions."""
    served = {"question only": 0, "question + doc version": 0}
    for key in served:
        cache: dict = {}
        for i in range(hours * per_hour):
            now = i / per_hour
            new = now >= change_h
            version = "returns@2026-12-01" if new else "returns@2025-06-10"
            right = "45 days" if new else "30 days"
            k = "return window" if key == "question only" else f"return window|{version}"
            hit = cache.get(k)
            if hit and now - hit[1] < ttl_h:
                served[key] += hit[0] != right
            else:
                cache[k] = (right, now)
    return served
