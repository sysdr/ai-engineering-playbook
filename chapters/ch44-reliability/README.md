# Chapter 44: Reliability

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Keep Spoke answering when the model provider fails: deadlines instead of timeouts, retries that do not make things worse, a backup model, a circuit breaker, and a reply that is never a raw error.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-reliability day
uv run spoke-reliability outage
uv run spoke-reliability runbook
uv run pytest chapters/ch44-reliability
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_reliability/client.py` | 44.1 | Jittered backoff inside a deadline |
| `src/spoke_reliability/client.py` | 44.2 | Serving with breaker, backup and a degraded reply |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 99% or more answered in the outage · zero raw errors · p95 under 10 s · under 1.5 calls per request.
