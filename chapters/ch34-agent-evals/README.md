# Chapter 34: Evaluating and debugging agents

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Grade what an agent did, not what it said; name each failure by its cause; and measure how often it succeeds every time, not just once.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-agent-evals suite
uv run spoke-agent-evals passk
uv run spoke-agent-evals replay
uv run pytest chapters/ch34-agent-evals
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_agent_evals/harness.py` | 34.1 | Three layers of grading |
| `src/spoke_agent_evals/diagnose.py` | 34.2 | Failure rules |
| `src/spoke_agent_evals/harness.py` | 34.3 | pass@k and pass^k |
| `src/spoke_agent_evals/replay.py` | 34.4 | Recorder, player and drift |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** two causes fixed by changing the agent, not the tasks · pass^5 rises · the replay still passes for today’s date.
