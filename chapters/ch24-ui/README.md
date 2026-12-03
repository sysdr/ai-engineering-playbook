# Chapter 24: Interfaces for AI apps

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Put Spoke in front of customers: answers that start appearing fast, sources people can check, a Stop button that saves money, and feedback that leads straight back to what went wrong.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-web --demo  # then open http://127.0.0.1:8024
uv run pytest chapters/ch24-ui
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_web/app.py` | 24.1 | The streaming endpoint |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** event order test green · sources open the right section · one correction joined to its trace · Stop recorded on the trace when using a real model.
