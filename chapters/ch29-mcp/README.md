# Chapter 29: Model Context Protocol

Part IV, Agents and Agentic Systems (L3). Status: code, tests and chapter text done.

Expose Spoke’s order tools once, as an MCP server, so any agent can use them, and make sure every call acts only for the customer who signed in.

Everything runs offline by default with stand-ins that play the model. Steps that call a real model say so; for those, run
`uv sync --all-packages --extra llm` and set a provider key such as `ANTHROPIC_API_KEY`.

```bash
uv run spoke-mcp demo
uv run spoke-mcp serve
uv run spoke-mcp token 86
```

| File | Listing | What it shows |
| --- | --- | --- |
| `src/spoke_mcp/server.py` | 29.1 | Spoke’s order tools as an MCP server |
| `src/spoke_mcp/auth.py` | 29.2 | Checking a token on every request |

Lines between `# --8<-- [start:x]` and `# --8<-- [end:x]` are pulled into the book at build time,
so the code in the book is the code that the tests run.

**Pass bar for the lab:** 401 without a token · bad tokens rejected · own orders only · refunds need the write scope · your new tool has its own scope and test.
