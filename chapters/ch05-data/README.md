# Chapter 5: Data foundations

Part I, Foundations (L0). Status: code, tests and chapter text done.

Turn a messy helpdesk export into data you can trust: fix what has one right answer, quarantine what needs a person, join without losing rows, and split without leaking the answer into the test.



```bash
uv run spoke-dataprep run
uv run pytest chapters/ch05-data
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_dataprep/clean.py` | 5.1 | Cleaning: fix what has one answer, quarantine the rest with a reason |
| `src/spoke_dataprep/joinsplit.py` | 5.2 | A join that cannot add or drop tickets |
| `src/spoke_dataprep/joinsplit.py` | 5.3 | Splitting by customer and by time |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** each kind of damage found by hand · a broken parser caught by a check · a new kind of damage cleaned and tested · the leakage numbers explained.
