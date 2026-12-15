# Chapter 27: Agent fundamentals and workflow patterns

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Write the agent loop yourself in 30 lines, learn the five workflow patterns that solve most problems before you need an agent, and know which one a task calls for.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-agent ask "I want a refund for order 193"
uv run spoke-agent patterns
uv run pytest chapters/ch27-agent-patterns
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_agents/loop.py` | 27.1 | The agent loop |
| `src/spoke_agents/shop.py` | 27.2 | Spoke’s first three tools |
| `src/spoke_agents/patterns.py` | 27.3 | Prompt chaining with a gate |
| `src/spoke_agents/patterns.py` | 27.4 | Sectioning and voting |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the refund path looks up before it acts · order 90 reveals nothing · both budgets stop a runaway loop · all five patterns run · tests green.
