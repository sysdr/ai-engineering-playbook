# Chapter 33: Memory and long-horizon work

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Keep an agent working through a job bigger than its context window and longer than one session, without losing the one fact that changes everything later.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-long compare
uv run pytest chapters/ch33-long-horizon
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_long/long.py` | 33.1 | Clearing and compaction |
| `src/spoke_long/long.py` | 33.2 | One session of long work |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** you can explain every “memo used” number · your short compaction prompt keeps the memo · the planted note is stopped before it reaches the notes file.
