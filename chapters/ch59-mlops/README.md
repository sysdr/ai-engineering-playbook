# Chapter 59: Experiment tracking and MLOps

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Once you train models, you own them. Track every run with its data and code, promote models through a gate that checks what matters, and watch production traffic for drift before anyone grades a ticket.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-mlops demo
uv run pytest chapters/ch59-mlops
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_mlops/tracker.py` | 59.1 | A run tracker in SQLite |
| `src/spoke_mlops/registry.py` | 59.2 | The promotion gate |
| `src/spoke_mlops/drift.py` | 59.3 | Population stability index |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the gate decisions reproduced · lineage found for one run · the effect of a looser gate explained · the milder-drift PSI reported.
