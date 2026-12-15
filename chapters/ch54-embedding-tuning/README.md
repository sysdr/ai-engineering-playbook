# Chapter 54: Embedding and reranker tuning

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Turn SpokeGPT into a search embedder with contrastive training, add hard negatives, try a query adapter on top of an embedder you cannot retrain, and score all of it on Chapter 16’s labeled customer questions, next to the keyword search it has to beat.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-embed eval
uv run spoke-embtune compare
uv run pytest chapters/ch54-embedding-tuning
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_embtune/encoder.py` | 54.1 | InfoNCE: every query against every document |
| `src/spoke_embtune/tune.py` | 54.2 | Contrastive tuning |
| `src/spoke_embtune/adapter.py` | 54.3 | A query adapter on a frozen embedder |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the comparison table, run on your machine · twenty hard negatives read and classified · a recommendation that cites the BM25 row.
