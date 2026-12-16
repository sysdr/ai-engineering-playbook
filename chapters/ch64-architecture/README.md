# Chapter 64: Reference architectures for AI systems

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

Everything you have built for Spoke now has to work for a million people. Turn users into requests, tokens, dollars and storage, draw the architecture that carries them, and review it the way a senior engineer would: as data, with rules, before anything breaks.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-arch
uv run spoke-arch --design v2
uv run pytest chapters/ch64-architecture
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_arch/load.py` | 64.1 | From users to messages, peak load and monthly cost |
| `src/spoke_arch/review.py` | 64.2 | Architecture review rules |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** one assumption challenged with its effect · each blocker’s production symptom described · the rate-limit threshold found · a retention rule with a test.
