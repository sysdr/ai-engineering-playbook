# Chapter 38: Error analysis

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Read real traces before you write a single eval, name what goes wrong in your own words, and rank the failures by the harm they do.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-errors read
uv run spoke-errors review
uv run spoke-errors feedback
uv run spoke-errors agree
uv run pytest chapters/ch38-error-analysis
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_errors/taxonomy.py` | 38.1 | Codes, written from the notes |
| `src/spoke_errors/taxonomy.py` | 38.2 | An LLM labeler and Cohen’s kappa |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** your own taxonomy, ranked by harm · the trace where your saturation curve went flat · a decision, per code, to automate or not, backed by kappa.
