# Chapter 15: Running models locally

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

Open-weight models run on a laptop, a workstation or your own server. Work out what fits in memory, put a local model behind the same interface as the cloud ones, run the same tests against it, and decide with numbers when local is worth it. Then prove all of Part II with one command.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-local memory --context 32768
uv run spoke-local compare
uv run spoke-local report
uv run pytest chapters/ch15-local-models
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_local/memory.py` | 15.1 | Memory for weights plus KV cache |
| `src/spoke_local/backend.py` | 15.2 | A playbook.llm backend for any OpenAI-compatible server |
| `src/spoke_local/compare.py` | 15.3 | When the API bill equals the cost of your own machine |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the 32k memory answer · the break-even volume at $400 a month · a one-paragraph recommendation to the owner, with the numbers that support it · all 8 capstone lines PASS.
