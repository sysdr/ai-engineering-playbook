# Chapter 21: Search quality: query understanding and ranking

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Treat Spoke’s search like a search engineer would: understand the query, grade results on a scale instead of right or wrong, and learn the ranking from data without being fooled by clicks.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-rank eval
uv run spoke-rank eval --understand
uv run pytest chapters/ch21-search-quality
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_rank/understand.py` | 21.1 | Three routes, three systems |
| `../ch16-embeddings/src/spoke_embed/metrics.py` | 21.2 | nDCG@10 in nine lines |
| `src/spoke_rank/judgments.py` | 21.3 | Simulated clicks and inverse propensity weighting |
| `src/spoke_rank/ltr.py` | 21.4 | A pairwise ranker in 20 lines |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** learned ranker above hybrid on held-out folds · router test green · a written decision on query understanding backed by your messy set.
