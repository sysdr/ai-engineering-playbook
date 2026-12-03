# Chapter 20: Advanced retrieval

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Find the questions your Chapter 19 pipeline still misses, name why each one fails, and add only the upgrade that fixes that failure.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-adv eval
uv run pytest chapters/ch20-advanced-retrieval
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_adv/queries.py` | 20.1 | Multi-query retrieval |
| `src/spoke_adv/contextual.py` | 20.2 | One sentence of context per chunk, cached |
| `src/spoke_adv/graph.py` | 20.3 | Entities, the graph, and expansion |
| `src/spoke_adv/maxsim.py` | 20.4 | MaxSim, the scoring rule behind ColBERT and ColPali |
| `src/spoke_adv/agentic.py` | 20.5 | Search until the judge says enough, or the budget runs out |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** graph at least 0.10 above baseline on the multi-document slice · all tests green · a one-line note for each upgrade: slice, gain, cost, keep or drop.
