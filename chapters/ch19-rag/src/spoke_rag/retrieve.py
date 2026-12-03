"""The query path: permission filter, two searches, fusion, rerank, with a trace."""

from __future__ import annotations
import time
from dataclasses import dataclass, field
import numpy as np
from spoke_embed.corpus import Doc
from spoke_embed.embedders import Embedder
from spoke_embed.keyword import BM25
from .chunking import Chunk, chunk_fixed, chunk_markdown, with_address
from .hybrid import reciprocal_rank_fusion
from .rerank import Reranker


@dataclass
class Trace:
    question: str
    groups: list[str]
    bm25_ids: list[str] = field(default_factory=list)
    vector_ids: list[str] = field(default_factory=list)
    fused_ids: list[str] = field(default_factory=list)
    rerank_scores: list[float] = field(default_factory=list)
    context_ids: list[str] = field(default_factory=list)
    latency_ms: dict = field(default_factory=dict)


class Retriever:
    def __init__(
        self,
        docs: list[Doc],
        embedder_factory,
        chunker: str = "structure",
        search: str = "hybrid",
        reranker: Reranker | None = None,
    ):
        self.chunks: list[Chunk] = []
        for d in docs:
            parts = (
                chunk_markdown(d.id, d.text)
                if chunker == "structure"
                else chunk_fixed(d.id, d.text)
            )
            for c in parts:
                c.meta = {"audience": d.audience, "title": d.title}
                self.chunks.append(c)
        texts = [
            with_address(c.meta["title"], c) if chunker == "structure" else c.text
            for c in self.chunks
        ]
        self.embedder: Embedder = embedder_factory(texts)
        self.vectors = self.embedder.embed(texts)
        self.keyword = BM25(texts, [str(i) for i in range(len(texts))])
        self.texts, self.search_mode, self.reranker = texts, search, reranker
        self.audience = np.array([c.meta["audience"] for c in self.chunks])

    # --8<-- [start:retrieve]
    def retrieve(
        self, question: str, groups: list[str], k: int = 5, shortlist: int = 50
    ) -> tuple[list[Chunk], Trace]:
        tr = Trace(question, groups)
        t0 = time.perf_counter()
        allowed = np.isin(self.audience, groups)  # (1) ACL inside the search
        q = self.embedder.embed([question])[0]
        scores = np.where(allowed, self.vectors @ q, -np.inf)
        vec = [str(i) for i in np.argsort(-scores)[:shortlist] if allowed[i]]
        kw = [
            i
            for i, _ in self.keyword.search(question, shortlist * 3)
            if allowed[int(i)]
        ][:shortlist]
        tr.vector_ids, tr.bm25_ids = vec, kw
        ranked = {"vector": vec, "keyword": kw}.get(
            self.search_mode
        ) or reciprocal_rank_fusion(
            [kw, vec], top_n=shortlist
        )  # (2) hybrid by default
        tr.fused_ids = ranked
        tr.latency_ms["retrieve"] = (time.perf_counter() - t0) * 1000
        if self.reranker:  # (3) read the shortlist closely
            t1 = time.perf_counter()
            s = self.reranker.score(
                question, [self.texts[int(i)] for i in ranked]
            )
            order = sorted(range(len(ranked)), key=lambda j: -s[j])
            ranked, tr.rerank_scores = (
                [ranked[j] for j in order],
                [s[j] for j in order],
            )
            tr.latency_ms["rerank"] = (time.perf_counter() - t1) * 1000
        top = _drop_repeats(
            [self.chunks[int(i)] for i in ranked], k
        )  # (4) no near-copies
        tr.context_ids = [c.id for c in top]
        return top, tr

    # --8<-- [end:retrieve]


def _drop_repeats(chunks: list[Chunk], k: int) -> list[Chunk]:
    """Overlap can make two chunks nearly the same; the model needs only one."""
    seen, out = set(), []
    for c in chunks:
        key = " ".join(c.text.split()[-25:])
        if key not in seen:
            seen.add(key)
            out.append(c)
        if len(out) == k:
            break
    return out


def doc_ranking(chunks: list[Chunk]) -> list[str]:
    """For doc-level metrics: documents in the order their first chunk appears."""
    return list(dict.fromkeys(c.doc_id for c in chunks))
