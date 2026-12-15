# Chapter 63: Interpretability basics

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Look inside the router. Linear probes find where it stores the intent, the logit lens reads its guess halfway through, and one vector added to one layer turns order tickets into refunds. Then the Part VI capstone checks every model you built.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-interp probe
uv run spoke-interp steer
uv run spoke-models report
uv run pytest chapters/ch63-interpretability
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_interp/probe.py` | 63.1 | A linear probe |
| `src/spoke_interp/probe.py` | 63.2 | The logit lens |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** probe and steering tables reproduced · the steering result at layer 1 explained · spoke-models report at 7 of 7.
