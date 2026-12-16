# Chapter 69: From research to roadmap

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

Every week brings a paper or launch that claims to change everything. Turn five such claims into one-page briefs that can be checked, price each as a bet, and learn when a cheap test is worth more than a confident plan.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-research briefs
uv run spoke-research
uv run pytest chapters/ch69-research
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_research/brief.py` | 69.1 | Five checks a brief must pass |
| `src/spoke_research/bet.py` | 69.2 | Expected value with and without a spike |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a fixed brief · the probability at which voice changes call · an explanation of the false-pass effect · one new brief and bet.
