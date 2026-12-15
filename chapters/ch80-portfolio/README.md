# Chapter 80: A portfolio that proves skill

Part IX, Getting Hired (Career). Status: code, tests and chapter text done.

Turn the eight capstones you built into a portfolio a hiring manager can judge in a minute: each project with a problem, a measured result, a command that reproduces it, a demo and an honest limitation, and the three that fit the job shown first.

Everything runs offline. The checkers read files you write, so the numbers are your own.

```bash
uv run spoke-portfolio
uv run spoke-portfolio readme --posting applied-ai-product
uv run spoke-career
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_portfolio/lint.py` | 80.1 | Check each project, then feature the best fit |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 8 of 8 projects ready · your own links and numbers · a README per posting · 4 PASS lines · the whole test suite green.
