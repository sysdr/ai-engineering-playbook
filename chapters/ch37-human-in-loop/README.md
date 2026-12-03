# Chapter 37: Humans in the loop

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Decide which agent actions need a person, make sure the right person decides with the facts in front of them, and keep a record no one can quietly change.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-hitl demo
uv run spoke-hitl audit
uv run pytest chapters/ch37-human-in-loop
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_hitl/gate.py` | 37.1 | The approval policy |
| `src/spoke_hitl/gate.py` | 37.2 | Gate, queue and decision |
| `src/spoke_hitl/audit.py` | 37.3 | A hash-chained audit log |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** tampering is caught at the entry you edited · the e-bike policy change shows up in the queue · the report’s evals row improves without changing its threshold.
