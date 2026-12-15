# Chapter 16: Embeddings and semantic search

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Turn the Spoke & Chain help center into vectors, search it by meaning, and learn exactly where meaning search goes blind.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-embed eval
uv run pytest chapters/ch16-embeddings
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_embed/embedders.py` | 16.1 | Normalize once, then a dot product is cosine |
| `src/spoke_embed/index.py` | 16.2 | Exact search that knows which model made its vectors |
| `src/spoke_embed/index.py` | 16.3 | An IVF index in 25 lines |
| `src/spoke_embed/keyword.py` | 16.4 | BM25, the keyword baseline every search system still runs |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** semantic recall@10 ≥ 0.75 · a one-line note on which query type each search wins · the fingerprint mismatch raises an error. Then record the same table for one real model; Chapter 19 uses it.
