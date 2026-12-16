# Chapter 9: Choosing a model

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

Pick models the way you pick any part: write down what it must do, test every candidate on the same cases, and buy the cheapest one that passes. Do it for three Spoke tasks and watch the answer differ for each.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-choose
uv run spoke-choose --live
uv run pytest chapters/ch09-choosing-models
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_choose/compare.py` | 9.1 | Run every case on a model and log quality, cost and latency |
| `src/spoke_choose/compare.py` | 9.2 | The cheapest model that clears both bars |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** three picks explained from the table · the saving from a lower reply bar computed · one refund failure worked out by hand.
