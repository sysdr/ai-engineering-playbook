# Chapter 28: Designing tools models use well

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Treat every tool as a prompt the model reads on every request: fewer tools, one job each, names and descriptions that say when to use them, and results the next step can act on.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-tools eval
uv run spoke-tools lint
uv run spoke-tools eval --live
uv run pytest chapters/ch28-tool-design
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_tools/catalog.py` | 28.1 | Four tools, one per job |
| `src/spoke_tools/lint.py` | 28.2 | Lint a tool set before a model sees it |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** designed set lint-clean · your fifth tool passes lint · the planted duplicate is caught · with a key, the designed set scores higher and ties less.
