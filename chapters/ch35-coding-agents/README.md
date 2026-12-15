# Chapter 35: Coding agents and AI-assisted engineering

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Let an agent fix real code in a sandbox, and put a gate between its diff and your main branch that trusts evidence, not the agent’s word.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-coder demo
uv run spoke-coder solve --live
uv run pytest chapters/ch35-coding-agents
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_coder/workspace.py` | 35.1 | The coding agent’s tools |
| `src/spoke_coder/workspace.py` | 35.2 | Verify on protected tests |
| `src/spoke_coder/review.py` | 35.3 | The review gate |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the assert True agent is blocked · your special-casing check fires on a planted example and not on the careful agent’s diff.
