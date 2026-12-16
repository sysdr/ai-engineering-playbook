# Chapter 75: Pricing, feedback loops and trust

Part VIII, The Product Builder Track (P). Status: code, tests and chapter text done.

AI products have a cost for every use, so a price that ignores usage loses money on your best customers and overcharges your smallest. Compare four price plans on forty pilot shops, then turn shop staff’s edits into a feedback loop that cuts errors from 8% to 2% in twelve weeks.

Everything runs offline: model calls go to simulated models through playbook.llm, and the inputs are named assumptions you are meant to change.

```bash
uv run spoke-pricing
uv run spoke-pricing feedback
uv run pytest chapters/ch75-pricing
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_pricing/pricing.py` | 75.1 | Four price plans, judged on margin and fairness |
| `src/spoke_pricing/feedback.py` | 75.2 | Staff edits as a feedback loop |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a plan chosen and explained · a fair base fee found · the faster loop measured · a plan for the long tail.
