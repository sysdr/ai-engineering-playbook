"""The reader's portfolio: one entry per part capstone. Replace the links with your own."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Project:
    name: str
    problem: str            # one sentence a stranger understands
    number: str             # what moved, measured
    run: str                # one command that reproduces the number
    demo: str               # a link or a recording
    limitation: str         # what it does not do well
    repo: str
    skills: list[str] = field(default_factory=list)


PROJECTS = [
    Project("Member churn model", "Predict which club members will not renew next month.",
            "ROC AUC 0.805 on a later snapshot; PR AUC 0.50 against 0.13", "uv run spoke-digits report",
            "", "", "github.com/you/playbook/tree/main/chapters/ch06-classical-ml",
            ["python", "sql and data"]),
    Project("Local model layer", "Call any model, hosted or local, behind one tested interface.",
            "30 of 30 test cases on every backend; survives a model outage", "uv run spoke-local report",
            "youtu.be/your-demo-2", "local model is slower on long documents",
            "github.com/you/playbook/tree/main/chapters/ch15-local-models", ["cost and latency"]),
    Project("Help-center answers", "Answer customer questions from 46 help articles, with citations.",
            "recall@5 0.92 on 50 questions, up from 0.88", "uv run spoke-capstone report",
            "youtu.be/your-demo-3", "misses synonyms like 'send back' for 'return'",
            "github.com/you/playbook/tree/main/chapters/ch26-prototyping", ["rag", "evals"]),
    Project("Refund agent with approvals", "Let an agent issue refunds, with staff approval above $50.",
            "0 of 60 runs issued a refund over $100 without approval",
            "uv run spoke-hitl report", "youtu.be/your-demo-4",
            "without the gate, it passes only 58% of cases five runs in a row",
            "github.com/you/playbook/tree/main/chapters/ch37-human-in-loop",
            ["agents and tools", "security"]),
    Project("Production readiness", "Run the assistant with gates, tracing, caching and an incident drill.",
            "cost per conversation down 65%, quality within 3 points", "uv run spoke-infra report",
            "youtu.be/your-demo-5", "single region; no failover drill yet",
            "github.com/you/playbook/tree/main/chapters/ch51-incidents",
            ["evals", "llmops", "cost and latency", "security"]),
    Project("Distilled router", "Train a small model to route tickets, and gate its promotion.",
            "distilled student 49x faster, at 0.27 ms a ticket", "uv run spoke-models report",
            "youtu.be/your-demo-6", "the gate blocked it on 2 classes; not promoted yet",
            "github.com/you/playbook/tree/main/chapters/ch63-interpretability", ["fine-tuning"]),
    Project("Platform proposal", "Propose and defend one AI platform for five product teams.",
            "net $429,420 a month; payback in 0.7 months", "uv run spoke-lead report",
            "", "assumptions on ticket cost drive most of the result",
            "github.com/you/playbook/tree/main/chapters/ch71-leadership", ["system design"]),
    Project("Spoke for Shops", "Sell repair intake to bike shops, from problem to launch.",
            "21/21 spec cases; rollout paused once, then reached all 40 shops",
            "uv run spoke-product", "youtu.be/your-demo-8", "only tested with 40 pilot shops",
            "github.com/you/playbook/tree/main/chapters/ch76-launch",
            ["product", "ux for ai", "economics"]),
]
