# Chapter 79: Coding rounds and take-homes

Part IX, Getting Hired (Career). Status: code, tests and chapter text done.

Build a small RAG service in an hour the way reviewers hope you will: the smallest path that works, an eval on the data you were given, one measured improvement and a write-up that a stranger can run and believe.

Everything runs offline. The checkers read files you write, so the numbers are your own.

```bash
uv run spoke-takehome eval
uv run spoke-takehome sweep
uv run spoke-takehome eval --no-stemming
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_takehome/index.py` | 79.1 | BM25 in plain Python |
| `src/spoke_takehome/service.py` | 79.2 | Answer with citations, or abstain |
| `src/spoke_takehome/evals.py` | 79.3 | Four numbers from sixty questions |
| `src/spoke_takehome/check.py` | 79.4 | A reviewer's five-minute skim, as code |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a rebuild in 60 minutes with a number · a write-up with five sections · 7 of 7 ready.
