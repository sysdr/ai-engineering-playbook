# Chapter 68: Safety and alignment literacy

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

Every refusal policy fails in two directions: it answers things it should not, and it turns away people it should help. Measure both on Spoke’s own traffic, see why a better middle answer beats a better threshold, and learn to read the safety frameworks of the labs whose models you build on.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-safety --sweep
uv run spoke-safety
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_safety/policy.py` | 68.1 | A threshold policy and a three-way policy |
| `src/spoke_safety/policy.py` | 68.2 | Grading both failures on the same test set |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** the threshold curve sketched · labels reviewed · a safe-completion instruction · fewer hedged answers with no new failures · a framework summary.
