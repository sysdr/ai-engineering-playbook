# Chapter 10: Prompt engineering with a test set

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

A prompt is code that a model runs. Give it what code gets: a version number, a test set and a diff that shows what each change fixed and what it broke. Take Spoke’s reply prompt from 0 of 30 to 30 of 30, and catch a regression on the way.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-prompt
uv run spoke-prompt v3 v4
uv run spoke-prompt v2 v5 --live
uv run pytest chapters/ch10-prompting
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_prompt/score.py` | 10.1 | The checks every reply must pass |
| `src/spoke_prompt/prompts/v5.txt` | 10.2 | The final reply prompt, v5 |
| `src/spoke_prompt/score.py` | 10.3 | Score a version, keep the reasons, diff two versions |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** three new cases added · a v6 that is warmer and breaks nothing, shown by the diff · one sentence on why safety cases must never regress.
