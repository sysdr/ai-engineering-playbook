# Chapter 73: Specs as evals, and prototypes in a day

Part VIII, The Product Builder Track (P). Status: code, tests and chapter text done.

A prose spec for an AI feature cannot fail, so it cannot tell you when you are done. Write the repair-intake spec as 21 test cases instead, then build three prototypes in a day and watch the cases turn from failing to passing.

Everything runs offline: model calls go to simulated models through playbook.llm, and the inputs are named assumptions you are meant to change.

```bash
uv run spoke-spec
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_spec/spec.py` | 73.1 | The repair-intake spec, as cases |
| `src/spoke_spec/spec.py` | 73.2 | Linting the spec |
| `prompts/v2.txt` | 73.3 | Prototype v2, the prompt that passes the spec |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** each requirement mapped to a prompt sentence · the effect of removing one seen · R8 with three cases · v3 passing everything · a spec change with its reason.
