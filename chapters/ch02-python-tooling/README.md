# Chapter 2: Python and tooling for AI engineers

Part I, Foundations (L0). Status: code, tests and chapter text done.

Set up a Python project the way every later chapter is set up: one tool for versions and packages, a typed command-line program, tests, and a pipeline that checks every change.



```bash
uv run spoke-tool search gravel
uv run spoke-tool price NOPE; echo $?
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `pyproject.toml` | 2.1 | The whole project definition for spoke-tool |
| `src/spoke_tool/settings.py` | 2.2 | Settings read once, checked once, and typed afterward |
| `src/spoke_tool/cli.py` | 2.3 | A CLI whose output and exit codes other programs can trust |
| `src/spoke_tool/catalog.py` | 2.4 | Typed, read-only reads over the catalog |
| `ci/test.yml` | 2.5 | A complete CI workflow for a uv project |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 9 tests pass · Ruff clean · exit codes 0, 1 and 2 seen · a new command with a test · a green CI run on your own repository.
