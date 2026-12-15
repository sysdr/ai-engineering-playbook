# Chapter 26: Prototyping fast, and when to stop

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Test an AI idea in two days, decide with evidence whether to build it, iterate or stop, and finish Level 2 with one command that proves every part of Spoke works.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-capstone report --no-answers
uv run spoke-capstone report  # needs a model key
uv run pytest chapters/ch26-prototyping
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_capstone/decide.py` | 26.1 | A decision you can defend |
| `src/spoke_capstone/report.py` | 26.2 | One command checks every Part III pass bar |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** every row PASS, offline and with a model · one prototype decided with written reasons · the Part III diagram drawn from memory.
