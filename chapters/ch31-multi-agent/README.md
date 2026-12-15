# Chapter 31: Multi-agent systems and A2A

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Split a job across a lead agent and subagents when it really helps, measure what that costs, and let Spoke’s agents work with other companies’ agents over the A2A protocol.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-multi team
uv run spoke-multi a2a
uv run spoke-multi serve
uv run pytest chapters/ch31-multi-agent
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_multi/team.py` | 31.1 | A lead agent with isolated subagents |
| `src/spoke_multi/a2a.py` | 31.2 | The warranty desk’s agent card |
| `src/spoke_multi/a2a.py` | 31.3 | A task that asks for what it needs |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** you can state the token and context trade from your own numbers · the six-question run shows where parallel time pays · the A2A task pauses for input and completes · tests green.
