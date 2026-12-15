# Chapter 25: Voice and real-time apps

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Give Spoke a phone line: answer within 800 milliseconds of the caller going quiet, stop instantly when they interrupt, and know which stage to fix when the budget slips.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-voice bench
uv run spoke-voice bench --silence 0.2
uv run pytest chapters/ch25-voice
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_voice/turn.py` | 25.1 | A voice turn that speaks early and stops instantly |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** p50 under 800 ms with a written reason for your fix · first audio before the full answer · barge-in under 50 ms · all tests green.
