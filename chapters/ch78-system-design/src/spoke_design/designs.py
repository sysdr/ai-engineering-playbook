"""Eight worked designs, kept as data so they can be listed, compared and quizzed."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Design:
    name: str
    prompt: str
    numbers: str
    core: str
    evals: str
    risk: str


DESIGNS = [
    Design("support agent", "Answer customer questions and act on orders for 1M users",
           "300k conversations a month, 1.4 turns a second at peak",
           "router, retrieval over help articles, order tools with approvals",
           "resolution rate, groundedness, wrong-action rate", "a wrong refund or a leaked order"),
    Design("docs RAG", "Answer employee questions over 2M internal documents",
           "2M documents, 40M chunks, 5k questions a day",
           "hybrid search, reranker, permissions filter at query time",
           "recall@10, answer faithfulness, permission leaks", "showing a document the user may not see"),
    Design("code review agent", "Comment on every pull request in a 500-engineer company",
           "3k pull requests a day, 400 lines changed on average",
           "diff plus related files, rules from past reviews, one comment budget",
           "accepted-comment rate, false alarm rate", "noise that teaches people to ignore it"),
    Design("document extraction", "Turn 50k invoices a day into structured records",
           "50k pages a day, 30 fields each, 99% field accuracy needed",
           "layout model, schema-checked extraction, human queue for low confidence",
           "field accuracy by field, straight-through rate", "a wrong amount paid without review"),
    Design("voice booking", "Book service appointments by phone",
           "2k calls a day, reply in under 800 ms",
           "streaming speech in and out, small fast model, calendar tool",
           "booking success, time to first audio, hang-ups", "a double booking or a silent pause"),
    Design("search and recommendations", "Rank products for 10M shoppers",
           "2k queries a second, 50 ms budget",
           "embeddings retrieval, learned ranker, LLM only offline for labels",
           "NDCG, click-through in an A/B test", "a slow page, not a wrong answer"),
    Design("content moderation", "Review 5M user posts a day",
           "60 posts a second, most clearly fine",
           "cheap classifier first, LLM for the uncertain 5%, human appeals",
           "precision and recall per policy, appeal overturn rate", "removing legitimate speech at scale"),
    Design("analytics agent", "Answer business questions over the data warehouse",
           "300 analysts, 2k questions a day, 400 tables",
           "semantic layer, text-to-SQL, read-only role, show the query",
           "execution accuracy, answers checked by analysts", "a confident wrong number in a board deck"),
]
