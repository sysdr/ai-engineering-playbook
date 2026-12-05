# Chapter 50: Infrastructure for AI services

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Run Spoke as a real service: one container with honest health checks, enough replicas for the busiest hour, a quota sized in tokens, and a clear answer to “should we host our own model?”

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-infra serve
uv run spoke-infra size
uv run spoke-infra breakeven
uv run spoke-infra report
uv run pytest chapters/ch50-infra
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_infra/app.py` | 50.1 | Liveness and readiness that check only local state |
| `Dockerfile` | 50.2 | Spoke as a container |
| `src/spoke_infra/capacity.py` | 50.3 | Monthly cost of each option |
| `deploy/modal_llm.py` | 50.4 | An open model on serverless GPUs with Modal and vLLM |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** readiness unchanged with the breaker open · a written hosting decision with your own numbers · 13/13 in the report.
