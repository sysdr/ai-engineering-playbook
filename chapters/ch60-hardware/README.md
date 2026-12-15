# Chapter 60: Hardware and compute

Part VI, Models in Depth (L5). Status: code, tests and chapter text done.

Size a GPU plan on one page. Three formulas, memory, decode speed and training compute, tell you which GPU, how many, and the cost per million tokens, to within a factor of two and before anyone signs a contract.

Everything runs offline on one CPU core, with NumPy only, so the numbers in the book are reproducible on a laptop. No model key is needed.

```bash
uv run spoke-gpu plan
uv run spoke-gpu train --model 70B
uv run spoke-gpu check --seconds
uv run pytest chapters/ch60-hardware
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_gpu/calc.py` | 60.1 | Memory for serving |
| `src/spoke_gpu/calc.py` | 60.2 | Decode speed: memory or compute, whichever is slower |
| `src/spoke_gpu/calc.py` | 60.3 | Training time and memory |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a plan for each model with its assumptions written down · the assumption that moves the plan most, named · your own 6ND check.
