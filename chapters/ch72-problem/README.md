# Chapter 72: Finding the right problem

Part VIII, The Product Builder Track (P). Status: code, tests and chapter text done.

Most AI products fail because they solve the wrong problem, not because the model is weak. Take four ideas for a product sold to independent bike shops, test each on twenty real examples in one afternoon, and put a dollar value on each before anyone writes a spec.

Everything runs offline: model calls go to simulated models through playbook.llm, and the inputs are named assumptions you are meant to change.

```bash
uv run spoke-problem intake
uv run spoke-problem
uv run spoke-problem intake --live
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_problem/check.py` | 72.1 | Net value per shop per month, with a worst case |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** each miss classified · each call explained · a redesign that changes a call · a fifth idea priced.
