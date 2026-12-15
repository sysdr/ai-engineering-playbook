# Chapter 36: Computer use and browser agents

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Let an agent work in websites that have no API, and keep the pages it reads from giving it orders.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-browser snapshot
uv run spoke-browser demo
uv run pytest chapters/ch36-computer-use
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_browser/guard.py` | 36.1 | The browser guard |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** your rewritten injection still leaks nothing with the guard on · the password appears nowhere in the model’s messages after step 4.
