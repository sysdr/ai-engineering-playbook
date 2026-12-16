# Chapter 76: Launch, measure and defend

Part VIII, The Product Builder Track (P). Status: code, tests and chapter text done.

Launch Spoke for Shops the way careful teams launch AI: a checklist where every item is a check that runs, a staged rollout with guardrails that decide each week’s next step, and a clear view of which parts of the product a competitor cannot copy.

Everything runs offline: model calls go to simulated models through playbook.llm, and the inputs are named assumptions you are meant to change.

```bash
uv run spoke-launch checklist
uv run spoke-launch
uv run spoke-product
uv run pytest chapters/ch76-launch
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_launch/rollout.py` | 76.1 | Guardrails and the weekly decision |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a failing checklist item seen and fixed · a latency breach decided · a value guardrail added · 5 PASS lines with a sentence each.
