"""An architecture review as code: the design is data, and each rule returns findings."""

from __future__ import annotations

# Component: replicas, timeout (s), fallback, breaker, data it sees, region, owner, on the hot path
V1 = {
    "web": dict(replicas=3, timeout=30, owner="app", hot=True, data="pii"),
    "api": dict(replicas=1, timeout=None, owner="app", hot=True, data="pii"),
    "router-llm": dict(provider=True, fallback=None, breaker=False, timeout=None, owner="ai",
                       hot=True, data="pii", region="us"),
    "vector-db": dict(replicas=1, timeout=2, owner="ai", hot=True, data="public"),
    "answer-llm": dict(provider=True, fallback=None, breaker=False, timeout=60, owner="ai",
                       hot=True, data="pii", region="us"),
    "orders-db": dict(replicas=2, timeout=1, owner="data", hot=True, data="pii"),
    "evals": dict(gate=False, owner=None, hot=False),
    "ledger": dict(replicas=1, owner=None, hot=False),
}
PROVIDER_LIMIT_TPM = {"haiku": 4_000_000, "sonnet": 2_000_000}     # the tier Spoke has today
SLO_P95 = 6.0


# --8<-- [start:rules]
def review(design: dict, load: dict, redaction: bool, eu_users: bool) -> list:
    f = []
    for name, c in design.items():
        if c.get("hot") and c.get("replicas", 2) < 2:
            f.append(("blocker", f"{name}: one replica on the hot path"))        # (1)
        if c.get("provider") and not c.get("fallback"):
            f.append(("major", f"{name}: no fallback model"))
        if c.get("provider") and not c.get("breaker"):
            f.append(("major", f"{name}: no circuit breaker"))
        if c.get("hot") and c.get("timeout") is None:
            f.append(("major", f"{name}: no timeout"))                           # (2)
        if c.get("provider") and c.get("data") == "pii" and not redaction:
            f.append(("blocker", f"{name}: personal data sent to a provider unredacted"))
        if eu_users and c.get("region") == "us" and c.get("data") == "pii":
            f.append(("major", f"{name}: EU personal data processed in the US"))
        if c.get("owner") is None:
            f.append(("minor", f"{name}: no owner"))
    if not design.get("evals", {}).get("gate"):
        f.append(("major", "evals: changes ship without an eval gate"))           # (3)
    for model, tpm in load["peak_tpm"].items():
        if tpm * 2 > PROVIDER_LIMIT_TPM[model]:
            f.append(("major", f"{model}: peak {tpm:,.0f} tokens/min leaves < 2x headroom"))
    if load["p95"] > SLO_P95:
        f.append(("major", f"latency: chain p95 {load['p95']:.1f}s over the SLO"))
    order = {"blocker": 0, "major": 1, "minor": 2}
    return sorted(f, key=lambda x: order[x[0]])                                  # (4)
# --8<-- [end:rules]


def v2() -> dict:
    """The design after the review: every finding addressed."""
    d = {k: dict(v) for k, v in V1.items()}
    d["api"].update(replicas=3, timeout=8)
    d["vector-db"].update(replicas=2)
    for llm in ("router-llm", "answer-llm"):
        d[llm].update(fallback="other-provider", breaker=True, timeout=10, region="eu+us")
    d["evals"].update(gate=True, owner="ai")
    d["ledger"].update(replicas=2, owner="platform")
    return d
