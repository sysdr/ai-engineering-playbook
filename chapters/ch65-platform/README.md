# Chapter 65: Platforms and enablement

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

The retailer now has eight AI features, built by six teams in six different ways. Build a golden path: a scaffold that starts every new feature in the right shape, a linter that keeps it there, and a scorecard that shows the whole fleet at a glance.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-platform new returns-helper --owner support-ai
uv run spoke-platform lint features/returns-helper
uv run spoke-platform fleet
uv run pytest chapters/ch65-platform
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_platform/scaffold.py` | 65.1 | The config every AI feature starts from |
| `src/spoke_platform/lint.py` | 65.2 | The golden-path linter |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a new feature with no lint findings · a fix order with reasons · a new rule with a test · all tests pass.
