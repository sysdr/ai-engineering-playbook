# Chapter 19: RAG from first principles

Part III, Building AI Applications (L2). Status: sample chapter, core code done.

| File | Listing | What it does |
| --- | --- | --- |
| `src/spoke_rag/chunking.py` | 19.1 | Structure-aware chunking that never splits a table |
| `src/spoke_rag/metrics.py` | 19.2 | Recall@k and MRR |
| `src/spoke_rag/hybrid.py` | 19.3 | Reciprocal rank fusion |
| `src/spoke_rag/answer.py` | 19.4 | Grounded answers with citations and a `NO_ANSWER` path |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time.

```bash
uv run --package spoke-rag pytest chapters/ch19-rag/tests
```

**Pass bar for the lab:** recall@5 ≥ 0.80 on 50 real questions; 40 of 40 in-scope answers cited; 10 of 10 out-of-scope return `NO_ANSWER`; permission test green. The help-centre dataset, ingest CLI and eval runner come next.
