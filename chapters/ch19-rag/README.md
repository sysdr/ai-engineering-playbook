# Chapter 19: RAG from first principles

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Make Spoke answer from the shop’s own help center, prove it found the right pages, and make it say “I don’t know” when it should.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-rag eval --all
uv run spoke-rag ask "can I fly with my e-bike battery"  # needs a model key
uv run pytest chapters/ch19-rag
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_rag/chunking.py` | 19.1 | Structure-aware chunking |
| `src/spoke_rag/metrics.py` | 19.2 | Recall@k in eight lines |
| `src/spoke_rag/hybrid.py` | 19.3 | Reciprocal rank fusion |
| `src/spoke_rag/retrieve.py` | 19.4 | The query path, with a trace |
| `src/spoke_rag/answer.py` | 19.5 | Grounded answer with citations |
| `src/spoke_rag/answer.py` | 19.6 | Retrieve, assess, rewrite once, answer, verify |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** recall@5 ≥ 0.80 · every answered in-scope question cited and verified · 10/10 abstentions · permission tests green · a trace for every request.
