# Chapter 78: AI system design interviews: eight worked designs

Part IX, Getting Hired (Career). Status: code, tests and chapter text done.

Run a 45-minute AI system design round with a plan: pin down requirements, size the load and the bill in two minutes of arithmetic, draw an architecture you can defend, and show how you would know it works and what happens when it breaks.

Everything runs offline. The checkers read files you write, so the numbers are your own.

```bash
uv run spoke-design
uv run spoke-design grade answers/mine.md
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_design/sizing.py` | 78.1 | Back-of-envelope sizing for a support agent |
| `src/spoke_design/rubric.py` | 78.2 | The nine-part rubric |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a sizing you can explain · your answer at 16 of 18 or more · one spoken practice run.
