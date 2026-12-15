# Chapter 18: Data pipelines for AI

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Keep Spoke’s knowledge fresh: re-index only what changed, never pay twice for the same chunk, and carry permissions from the source all the way into the index.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-ingest run
uv run spoke-ingest dupes --threshold 0.5
uv run pytest chapters/ch18-data-pipelines
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_ingest/pipeline.py` | 18.1 | One sync pass over every source document |
| `src/spoke_ingest/ids.py` | 18.2 | Chunk ids that survive re-ingestion |
| `src/spoke_ingest/dedup.py` | 18.3 | MinHash with banding: find similar pairs without comparing all pairs |
| `src/spoke_ingest/pipeline.py` | 18.4 | Which documents are late? |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** zero embedding calls on an unchanged corpus · one chunk re-embedded for a one-section edit · deletion and permission tests green · freshness check reports no late documents.
