"""What the reader has built, with the evidence a reviewer can check."""

# skill -> (what you did, evidence a stranger can open, a number it moved). Empty = not done.
PROFILE = {
    "python": ("all labs in this book", "github.com/you/playbook", "427 tests pass"),
    "rag": ("help-center answers with citations (Part III)", "github.com/you/spoke-rag",
            "recall@5 0.92 on 50 questions"),
    "evals": ("release gate on 120 cases (Ch. 39)", "github.com/you/spoke-evals",
              "blocked a regressed prompt"),
    "agents and tools": ("refund agent with approval (Part IV)", "github.com/you/spoke-agent",
                         "8 of 8 permission cases right"),
    "llmops": ("tracing and dashboards (Ch. 40)", "", ""),
    "cost and latency": ("caching and routing (Ch. 42, 43)", "", ""),
    "security": ("", "", ""),
    "system design": ("", "", ""),
    "sql and data": ("text-to-SQL over the shop database (Ch. 22)", "github.com/you/spoke-sql",
                     "exec accuracy 0.85"),
}
