# Chapter 66: Agent identity, permissions and trust

Part VII, Architecture and Leadership (L6). Status: code, tests and chapter text done.

When Spoke’s agent refunds an order, who did it: the customer, the agent or the company? Give every agent action an identity that answers that question, with tokens that are signed, scoped to the task and gone in five minutes.

Everything runs offline and makes no model calls. The inputs are named assumptions: change them and rerun to see which decisions move.

```bash
uv run spoke-identity
uv run spoke-identity --design "user's token"
uv run pytest chapters/ch66-agent-identity
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_identity/tokens.py` | 66.1 | Issuing and verifying a signed agent token |
| `src/spoke_identity/delegate.py` | 66.2 | Delegating, then authorizing one action |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** each wrong decision explained · a revocation case that passes · refunds issued only after confirmation · all tests pass.
