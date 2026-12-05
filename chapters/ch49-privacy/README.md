# Chapter 49: Privacy and compliance

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Map every copy Spoke makes of what customers type, keep raw personal data out of all of them, and answer “delete everything about me” in a way you can prove.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-privacy map
uv run spoke-privacy delete
uv run pytest chapters/ch49-privacy
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_privacy/stores.py` | 49.1 | Redact before the first write, and keep the lineage |
| `src/spoke_privacy/delete.py` | 49.2 | Three ways to delete a person |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** zero raw contact details in any store · zero records left about the 25 people once the export keeps lineage · a retention period on every store.
