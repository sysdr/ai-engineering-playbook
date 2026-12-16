# Chapter 12: Model APIs in real code

Part II, Working with LLMs (L1). Status: code, tests and chapter text done.

A model call is a network call to someone else’s busy computer. Wrap it once, properly: one interface to any provider, retries that help instead of hurt, a fallback, a breaker, a cache and a ledger of every cent. Every later chapter calls models through this layer.

Everything runs offline: model calls go to simulated models through playbook.llm, so the numbers in the book are reproducible. Where a command takes --live, add it with an API key to measure real models.

```bash
uv run spoke-client
uv run spoke-client --outage
uv run pytest chapters/ch12-model-apis
uv run pytest chapters -q
```

| File | Listing | What it shows |
| --- | --- | --- |
| `packages/playbook/src/playbook/llm.py` | 12.1 | The core of playbook.llm: one call site and a swappable backend |
| `src/spoke_client/client.py` | 12.2 | Retry temporary errors with capped, jittered backoff |
| `src/spoke_client/client.py` | 12.3 | A circuit breaker for the main model |
| `src/spoke_client/client.py` | 12.4 | An exact-match cache in SQLite |
| `src/spoke_client/client.py` | 12.5 | One call: cache, main model, fallback, ledger |
| `src/spoke_client/client.py` | 12.6 | Stream a reply and record time to first token |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** each column explained · the outage cache question answered · per-feature fallback implemented with a passing test.
