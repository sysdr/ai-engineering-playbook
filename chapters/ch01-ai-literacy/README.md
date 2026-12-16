# Chapter 1: What AI is, and how to use it responsibly

Part I, Foundations (L0). Status: code, tests and chapter text done.

Know what today’s AI can and cannot do, test assistants on real work instead of trusting a demo, and keep customer data out of tools you do not control.



```bash
uv run spoke-diary run --offline
uv run spoke-diary redact "..."
uv run spoke-diary run --assistants fast smart
uv run pytest chapters/ch01-ai-literacy
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_diary/diary.py` | 1.1 | Four shop tasks, each with checks a machine can rerun |
| `src/spoke_diary/redact.py` | 1.2 | Removing personal data before text is sent anywhere |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the offline table reproduced · one task of your own with two checks · two real assistants compared · every answer judged by hand · one redaction gap found and written down.
