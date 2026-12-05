# Chapter 39: Building evals that gate releases

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Turn your failure taxonomy into a golden set, check what code can check, calibrate a judge for the rest, and let a gate, not a demo, decide what ships.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-gate judge
uv run spoke-gate compare
uv run pytest chapters/ch39-evals
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_gate/evals.py` | 39.1 | Checks that code can decide |
| `src/spoke_gate/evals.py` | 39.2 | Judge, calibration and correction |
| `src/spoke_gate/evals.py` | 39.3 | Paired bootstrap and the gate |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the gate ships v5 and blocks v6 for named reasons · v5 against itself ships · your new case fails on v6.
