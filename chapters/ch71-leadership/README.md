# Chapter 71: Leading the practice

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

Bring Part VII together into the document a lead actually writes: a one-page proposal for the company’s AI platform, with an ask, a list of things to stop and milestones anyone can check. Every number in it comes from code you can rerun the morning of the meeting.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-lead report
uv run spoke-lead proposal
uv run pytest chapters/ch71-leadership
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_lead/proposal.py` | 71.1 | Checks a proposal must pass |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 7 PASS lines · a failing check explained · the ordering check seen to fail and pass · a smaller proposal that still passes.
