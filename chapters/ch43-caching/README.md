# Chapter 43: Caching at every layer

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Lay out prompts so the provider’s cache can reuse them, cache answers only where a wrong hit cannot hurt, and key every cache so a policy change cannot serve yesterday’s answer.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-cache prompt
uv run spoke-cache semantic
uv run spoke-cache stale
uv run pytest chapters/ch43-caching
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_cache/prefix.py` | 43.1 | A model of the provider’s prefix cache |
| `src/spoke_cache/results.py` | 43.2 | An answer cache keyed on question and document versions |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** input cost down at least 40% at 60 chats per hour · a written decision on semantic caching for Spoke, backed by the sweep · zero stale answers after a policy change.
