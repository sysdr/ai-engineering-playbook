# Chapter 45: Multi-tenant AI products

Part V, Production AI Engineering (L4). Status: code, tests and chapter text done.

Serve three bike shops from one Spoke: limits that stop one shop’s rush from taking down the others, a cost per shop you can put next to its price, and documents that never cross from one shop to another.

Everything runs offline by default with stand-ins that play the model, so the numbers in the book are reproducible. To call a real model, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-tenants burst
uv run spoke-tenants costs
uv run spoke-tenants isolation
uv run pytest chapters/ch45-multi-tenant
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_tenants/limits.py` | 45.1 | A token bucket per tenant and weighted fair scheduling |
| `src/spoke_tenants/costs.py` | 45.2 | Direct and shared cost per tenant |
| `src/spoke_tenants/isolation.py` | 45.3 | The tenant is bound to the session, not chosen by the model |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** zero time-outs for the quiet tenants during the burst · every dollar attributed · zero cross-tenant documents retrieved.
