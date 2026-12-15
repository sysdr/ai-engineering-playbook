"""The AI features already running at the retailer, as their configs describe them."""

from __future__ import annotations

from .lint import HOURS, lint


def _cases(n, kinds=("normal",)):
    return [{"kind": kinds[i % len(kinds)]} for i in range(n)]


ALL = ("normal", "out_of_scope", "adversarial")
FLEET = {
    "spoke-chat": {"feature": {"owner": "support-ai", "data_class": "pii", "redaction": True},
                   "model": {"alias": "smart"}, "budget": {"usd_per_month": 12000},
                   "evals": {"min_cases": 20, "pass_rate": 0.9}, "cases": _cases(120, ALL)},
    "product-copy": {"feature": {"owner": "merch", "data_class": "internal"},
                     "model": {"alias": "gpt-5-mini"}, "budget": {},
                     "evals": {"min_cases": 20}, "cases": _cases(6)},
    "review-summary": {"feature": {"owner": "", "data_class": "pii", "redaction": False},
                       "model": {"alias": "fast"}, "budget": {"usd_per_month": 300},
                       "evals": {"min_cases": 20, "pass_rate": 0.85}, "cases": _cases(25)},
    "store-staff-qa": {"feature": {"owner": "retail-ops", "data_class": "internal"},
                       "model": {"alias": "anthropic/claude-sonnet-5-5"},
                       "budget": {"usd_per_month": 800}, "evals": {}, "cases": []},
    "returns-triage": {"feature": {"owner": "support-ai", "data_class": "pii", "redaction": True},
                       "model": {"alias": "fast"}, "budget": {"usd_per_month": 150},
                       "evals": {"min_cases": 20, "pass_rate": 0.9}, "cases": _cases(40, ALL)},
    "invoice-extract": {"feature": {"owner": "finance-eng", "data_class": "internal"},
                        "model": {"alias": "smart"}, "budget": {"usd_per_month": 90},
                        "evals": {"min_cases": 20, "pass_rate": 0.98}, "cases": _cases(40, ("normal",))},
    "search-rewrite": {"feature": {"owner": "search", "data_class": "public"},
                       "model": {"alias": "fast"}, "budget": {"usd_per_month": 400},
                       "evals": {"min_cases": 20, "pass_rate": 0.9}, "cases": _cases(60, ALL)},
    "hr-policy-bot": {"feature": {"owner": None, "data_class": "pii"},
                      "model": {"alias": "claude-opus-5-5"}, "budget": {},
                      "evals": {}, "cases": _cases(3)},
}


def scorecard(fleet: dict = FLEET) -> dict:
    rows = {name: lint(cfg) for name, cfg in fleet.items()}
    gaps = {}
    for f in rows.values():
        for rule, _ in f:
            gaps[rule] = gaps.get(rule, 0) + 1
    hours = sum(HOURS[r] for f in rows.values() for r, _ in f)
    return {"rows": rows, "compliant": sum(not f for f in rows.values()), "total": len(rows),
            "gaps": dict(sorted(gaps.items(), key=lambda x: -x[1])), "hours": hours}
