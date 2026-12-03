# Chapter 32: Agent frameworks and durable execution

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Choose a framework for what it saves you, not for its demo, and make agent work survive crashes and deploys so a refund is paid exactly once.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-durable crash
uv run spoke-durable agent
uv run pytest chapters/ch32-frameworks
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_durable/journal.py` | 32.1 | A step journal in SQLite |
| `src/spoke_durable/refund.py` | 32.2 | The refund workflow, made durable |
| `src/spoke_durable/agent.py` | 32.3 | The agent loop with every call journaled |
| `src/spoke_durable/lg.py` | 32.4 | Refund workflow in LangGraph |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** you can explain all three crash lines · the nondeterministic step is caught · without a key the customer is paid twice · the LangGraph run resumes from a second process.
