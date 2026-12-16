# Chapter 77: What companies test, and how to show it

Part IX, Getting Hired (Career). Status: code, tests and chapter text done.

Learn what each stage of an AI engineering interview loop is really checking, then map a real job posting to your own work so every requirement is either backed by a link and a number or on a short, dated plan to close it.

Everything runs offline. The checkers read files you write, so the numbers are your own.

```bash
uv run spoke-hire
uv run spoke-hire applied-ai-product
uv run spoke-hire path/to/it.txt
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_hire/mapping.py` | 77.1 | Label each skill and plan the next step |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** a plan for a real posting · your own profile · one new pattern · a dated proof for every missing must-have.
