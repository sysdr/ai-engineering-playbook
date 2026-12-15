# Chapter 46: Online experiments for AI features

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Find out whether a prompt that won offline actually helps customers: a sample size before you start, sticky assignment, a check that the split is honest, a stopping rule that survives peeking, guardrails, and the segment the average hides.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-ab plan
uv run spoke-ab peeking
uv run spoke-ab run
uv run spoke-ab srm
uv run pytest chapters/ch46-experiments
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_ab/stats.py` | 46.1 | Sample size and a group sequential decision |
| `src/spoke_ab/experiment.py` | 46.2 | The readout: split first, planned looks, then guardrails and segments |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a written plan before the run · SRM checked first · a decision that names every guardrail and channel.
