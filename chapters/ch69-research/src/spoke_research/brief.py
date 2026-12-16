"""A one-page research brief, as data, and the checks that make it decision-ready."""

from __future__ import annotations

from dataclasses import dataclass, field

OUR_EVALS = {"retrieval_recall@5", "answer_accuracy", "p95_latency_s", "cost_per_1k",
             "escalation_rate", "triage_accuracy"}
OUR_STACK = {"api_models", "hybrid_retrieval", "workflow_plus_agent", "web_chat"}


@dataclass
class Brief:
    idea: str
    claim: str                     # what the source says, in one sentence
    source: str                    # paper, post or talk, with a date
    metric: str                    # the eval in our suite it should move
    baseline: float | None         # today's value on that eval
    target: float | None           # the value that would justify building
    spike_days: int                # time box for the first test
    kill: list[str] = field(default_factory=list)   # results that stop the work
    needs: set[str] = field(default_factory=set)    # what it assumes about our stack


# --8<-- [start:check]
def check(b: Brief) -> list[str]:
    issues = []
    if b.metric not in OUR_EVALS:
        issues.append(f"metric '{b.metric}' is not in our eval suite")          # (1)
    if b.baseline is None or b.target is None:
        issues.append("no baseline and target on our own data")
    if not b.kill:
        issues.append("no kill criteria")                                       # (2)
    if b.spike_days > 10:
        issues.append(f"spike of {b.spike_days} days; time-box to 10 or fewer")
    missing = b.needs - OUR_STACK
    if missing:
        issues.append(f"assumes {', '.join(sorted(missing))}, which we do not run")  # (3)
    return issues
# --8<-- [end:check]


BRIEFS = [
    Brief("contextual retrieval", "Prepending a short context to each chunk before embedding "
          "cut retrieval failures by about a third", "Anthropic engineering post, Sep 2024",
          "retrieval_recall@5", 0.82, 0.88, 5,
          ["recall@5 gain under 3 points", "index cost over $400 a month"], {"hybrid_retrieval"}),
    Brief("long context, no RAG", "Million-token context windows make retrieval unnecessary",
          "vendor launch posts, 2025", "answer_accuracy", 0.91, None, 15, [], {"api_models"}),
    Brief("distilled router", "A small model distilled from a large one matches it on "
          "narrow classification", "Chapter 57 and distillation literature", "triage_accuracy",
          0.90, 0.90, 7, ["accuracy below 0.88", "p95 over 0.3 s"], {"api_models"}),
    Brief("voice channel", "Speech-to-speech models now hold natural phone conversations",
          "realtime API launches, 2025-2026", "customer_satisfaction", None, None, 10,
          ["task completion under 70% on 50 calls"], {"web_chat", "telephony"}),
    Brief("speculative decoding", "A draft model speeds up generation 2-3x with identical "
          "outputs", "Leviathan et al., 2023", "p95_latency_s", 3.75, 3.0, 5,
          ["speed-up under 1.3x"], {"self_hosted_models"}),
]
