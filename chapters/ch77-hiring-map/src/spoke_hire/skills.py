"""A small skill taxonomy: the words postings use, and where this book teaches each skill."""

SKILLS = {
    "python": (r"\bpython\b", "Ch. 2 Python and tooling"),
    "sql and data": (r"\bsql\b|pipeline|etl", "Ch. 5 Data foundations, Ch. 22 Text-to-SQL"),
    "rag": (r"retrieval|\brag\b|vector", "Ch. 19 RAG from first principles"),
    "evals": (r"evaluation|evals|benchmark|a/b test", "Ch. 39 Evals that gate releases"),
    "llmops": (r"monitoring|tracing|observability|deploy", "Ch. 40 Observability, Ch. 41 LLMOps"),
    "cost and latency": (r"cost|latency|budget", "Ch. 42 Cost and latency"),
    "agents and tools": (r"agent|tool calling|call tools|function calling",
                         "Ch. 27 Agent fundamentals, Ch. 28 Tools"),
    "security": (r"prompt injection|guardrail|safety", "Ch. 47 AI security, Ch. 48 Guardrails"),
    "system design": (r"system design|architecture|tradeoff", "Ch. 64 Architectures, Ch. 78"),
    "fine-tuning": (r"fine-tun|distill|lora", "Ch. 53 Fine-tuning, Ch. 57 Distillation"),
    "cloud": (r"kubernetes|cloud|aws|gcp|azure", "Ch. 50 Infrastructure"),
    "voice": (r"voice|real-time|realtime", "Ch. 25 Voice and real-time"),
    "product": (r"customer problems|specs?\b|prototype|outcomes", "Ch. 72 and 73"),
    "ux for ai": (r"\bux\b|approvals|undo|uncertainty", "Ch. 74 UX for AI"),
    "economics": (r"pricing|unit economics|billing", "Ch. 70 Economics, Ch. 75 Pricing"),
}
