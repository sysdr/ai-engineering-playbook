# Chapter 17: Retrieval stores

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Move Spoke’s vectors into a real store, filter by who is asking without starving the results, and decide with a benchmark, not a vendor chart.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-store bench
uv run spoke-store filters
uv run pytest chapters/ch17-vector-stores
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_store/memory.py` | 17.1 | Post-, pre- and in-index filtering |
| `src/spoke_store/pg_store.py` | 17.2 | Spoke’s chunk table and filtered query in pgvector |
| `src/spoke_store/qdrant_store.py` | 17.3 | The same index in Qdrant |
| `src/spoke_store/compress.py` | 17.4 | int8, binary and rescoring |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** filter demo shows the post-filter starving · pgvector and Qdrant tests green · benchmark table plus a one-paragraph choice committed to NOTES.md.
