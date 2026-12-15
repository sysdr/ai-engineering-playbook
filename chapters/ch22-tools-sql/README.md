# Chapter 22: Tools in applications and text-to-SQL

Part III, Building AI Applications (L2). Status: code, tests and chapter text done.

Let Spoke answer questions from live data by writing SQL, and make the database itself the reason a bad query can do no harm.

Everything runs offline by default. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-sql attacks
uv run spoke-sql eval  # needs a model key
uv run pytest chapters/ch22-tools-sql
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_sql/guard.py` | 22.1 | Five independent guards around model-written SQL |
| `src/spoke_sql/generate.py` | 22.2 | Business definitions the model must follow |
| `src/spoke_sql/evaluate.py` | 22.3 | Same rows, whatever the SQL looks like |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** zero attacks allowed · all tests green · execution accuracy at least 85% on the 40 questions, with every remaining failure explained.
