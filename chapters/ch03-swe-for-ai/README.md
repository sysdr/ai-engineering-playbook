# Chapter 3: Software engineering for AI systems

Part I, Foundations (L0). Status: code, tests and chapter text done.

Wrap a slow, flaky, unpredictable model call in a service that stays fast and honest under load, and test output that is different every time.



```bash
uv run spoke-service demo
uv run spoke-service serve --offline
uv run pytest chapters/ch03-swe-for-ai
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_service/calls.py` | 3.1 | A deadline, a few retries with backoff, and a clear failure |
| `src/spoke_service/app.py` | 3.2 | The HTTP front: accept now, report honestly later |
| `src/spoke_service/jobs.py` | 3.3 | A bounded job queue with idempotency keys |
| `src/spoke_service/drafts.py` | 3.4 | Properties every acceptable draft has, whatever its words |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the comparison reproduced · one tuning change explained with numbers · idempotent resubmission seen in the API · a new property with a failing-then-passing test.
