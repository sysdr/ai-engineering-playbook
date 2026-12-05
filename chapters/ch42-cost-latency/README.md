# Chapter 42: Cost and latency engineering

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Find out where each dollar and each second goes in a conversation, pull the levers that cost no quality, and prove it with the gate before you pull the ones that do.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-cost levers
uv run pytest chapters/ch42-cost-latency
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_cost/model.py` | 42.1 | Prices, speed and the cost of one call |
| `src/spoke_cost/simulate.py` | 42.2 | A router that leans toward quality |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** cost under $9 per thousand conversations · p50 down 25% or more · every kept step “equal” by the gate.
