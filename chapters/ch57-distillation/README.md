# Chapter 57: Distillation and small models

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Make the router 80 times faster. A student a quarter of its size learns from the router’s answers, and from how sure the router was, and keeps most of its accuracy on wording neither model has seen.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-distill compare --save
uv run pytest chapters/ch57-distillation
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_distill/distill.py` | 57.1 | Training a student on hard or soft targets |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the table reproduced · results at two other temperatures · the data-versus-signal split measured · a fallback threshold chosen with its accuracy and latency.
