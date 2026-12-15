# Chapter 11: Context engineering

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

The model knows only what is in its context window. Decide what goes in, what gets compacted and in what order, with a fixed token budget. Build a budgeter for Spoke’s long chats and measure what each strategy keeps.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-context
uv run spoke-context --show 0
uv run pytest chapters/ch11-context
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_context/budget.py` | 11.1 | Compact old turns into case notes |
| `src/spoke_context/budget.py` | 11.2 | Build a context in a fixed order under a hard budget |
| `src/spoke_context/budget.py` | 11.3 | Audit each strategy by the facts it kept |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the budget where truncation recovers found · a frame-size fact kept by compaction · one fix for the retrieval miss, with the audit rerun.
