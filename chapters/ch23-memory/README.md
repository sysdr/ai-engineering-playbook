# Chapter 23: Conversation state and memory

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Keep long chats inside a token budget, remember the few facts about a customer that make the next chat better, and make every one of them visible and deletable.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-memory demo
uv run pytest chapters/ch23-memory
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_memory/history.py` | 23.1 | History that stays inside a budget |
| `src/spoke_memory/memory.py` | 23.2 | Extract, filter, update in place |
| `src/spoke_memory/memory.py` | 23.3 | Deletion that reaches every copy |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** history stays under budget · the size update replaced the old fact · secret and instruction both refused · nothing left after forget · all tests green.
