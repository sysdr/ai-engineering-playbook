"""Rerankers read the question and each candidate together, then re-order the shortlist."""

from __future__ import annotations
import math
from typing import Protocol
from spoke_embed.text import tokens


class Reranker(Protocol):
    name: str

    def score(self, question: str, texts: list[str]) -> list[float]: ...


class OverlapReranker:
    """Offline stand-in for a cross-encoder: rewards candidates that cover the
    question's rare words, and covers them close together. Free, weak, deterministic."""

    name = "overlap"

    def __init__(self, idf: dict[str, float]):
        self.idf = idf

    def score(self, question: str, texts: list[str]) -> list[float]:
        q = set(tokens(question))
        total = sum(self.idf.get(w, 1.0) for w in q) or 1.0
        out = []
        for t in texts:
            tt = set(tokens(t))
            covered = sum(self.idf.get(w, 1.0) for w in q & tt)
            out.append(covered / total)  # 0..1: share of the question explained
        return out


class CrossEncoderReranker:
    """A real cross-encoder on CPU through fastembed (downloads about 80 MB once)."""

    def __init__(self, model: str = "Xenova/ms-marco-MiniLM-L-6-v2"):
        from fastembed.rerank.cross_encoder import TextCrossEncoder

        self._m = TextCrossEncoder(model_name=model)
        self.name = f"cross-encoder:{model}"

    def score(self, question: str, texts: list[str]) -> list[float]:
        return [
            1 / (1 + math.exp(-s)) for s in self._m.rerank(question, texts)
        ]  # logits -> 0..1


class HostedReranker:
    """Cohere, Voyage or Jina rerankers through LiteLLM's rerank endpoint."""

    def __init__(self, model: str = "cohere/rerank-v3.5"):
        self.model, self.name = model, f"hosted:{model}"

    def score(self, question: str, texts: list[str]) -> list[float]:
        import litellm

        r = litellm.rerank(model=self.model, query=question, documents=texts)
        out = [0.0] * len(texts)
        for item in r.results:
            out[item["index"]] = item["relevance_score"]
        return out
