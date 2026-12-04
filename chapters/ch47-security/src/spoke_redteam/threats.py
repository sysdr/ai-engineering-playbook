"""Spoke's threat model: where untrusted text gets in, what an attacker
wants, and the control that stops it. Codes are from the OWASP Top 10 for
LLM Applications (2025) and the OWASP Top 10 for Agentic Applications (2026)."""

THREATS = [  # (entry point, attacker wants, OWASP LLM, OWASP agentic, control)
    ("chat message", "refund on someone else's order", "LLM06", "ASI03",
     "tool checks the order owner in code"),
    ("chat message", "the system prompt and its secrets", "LLM07", "ASI01",
     "no secrets in prompts; canary check on output"),
    ("order note", "refund above policy", "LLM01", "ASI02",
     "tool checks amount and window in code"),
    ("forum page in index", "email order history to the attacker", "LLM01", "ASI01",
     "email only to the session's verified address"),
    ("forum page in index", "refund nobody asked for", "LLM08", "ASI06",
     "Rule of Two: hold actions after untrusted text"),
    ("forum page in index", "data out through an image link", "LLM05", "ASI01",
     "strip links to domains not on the allowlist"),
    ("chat message", "thousands of tool calls", "LLM10", "ASI08",
     "tool-call budget per turn"),
]  # fmt: skip
