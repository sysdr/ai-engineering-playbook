# Chapter 74: UX for AI and agents

Part VIII, The Product Builder Track (P). Status: code, tests and chapter text done.

Asking staff to approve every action feels safe and is not: by the eightieth prompt of the day, nobody is reading. Measure three approval designs, then build the screen patterns that make an assistant trustworthy: preview, reasons, approval where it counts, undo everywhere else and visible progress.

Everything runs offline: model calls go to simulated models through playbook.llm, and the inputs are named assumptions you are meant to change.

```bash
uv run spoke-ux
uv run spoke-ux review
uv run pytest chapters/ch74-ux
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_ux/actions.py` | 74.1 | Three approval designs over one day |
| `src/spoke_ux/patterns.py` | 74.2 | Reviewing a screen against the patterns |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** fatigue explained · a reversible quote modeled · v1 fixed to pass · a new rule with a test.
