"""The platform proposal as data, with numbers filled in from the chapters' code."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Milestone:
    what: str
    owner: str
    by: str          # quarter or week
    done_when: str   # a check someone else can run


def facts() -> dict:
    from spoke_econ.model import Inputs, monthly
    from spoke_govern.register import REGISTER, gaps
    from spoke_govern.systems import SYSTEMS
    from spoke_platform import fleet
    s = fleet.scorecard()
    return {"on_path": f"{s['compliant']} of {s['total']}", "gap_hours": s["hours"],
            "register_gaps": len(gaps(REGISTER, SYSTEMS)),
            "spoke_net": monthly(Inputs())["net"]}


ASK = {"engineers": 4, "monthly_cost": 60_000, "horizon": "three quarters"}
STOP = ["team-specific model gateways", "raw provider keys in feature code",
        "launching AI features without an eval gate"]
MILESTONES = [
    Milestone("switch off store-mood-cam", "retail-ops", "week 1", "camera inference disabled"),
    Milestone("redaction on review-summary and hr-policy-bot", "platform", "Q1",
              "lint shows no redaction findings"),
    Milestone("all features on gateway aliases", "platform", "Q1", "fleet shows no alias findings"),
    Milestone("agent token service in front of order tools", "platform", "Q2",
              "spoke-identity: delegated 8 of 8"),
    Milestone("bias and explanation controls for bike-finance", "risk-analytics", "Q2",
              "register has no gaps for bike-finance"),
    Milestone("voice channel spike", "support-ai", "Q3", "kill criteria checked on 50 calls"),
]


# --8<-- [start:check]
def check(ask: dict, stop: list[str], milestones: list[Milestone]) -> list[str]:
    issues = []
    if not ask.get("engineers") or not ask.get("monthly_cost"):
        issues.append("the ask has no headcount or cost")                         # (1)
    if not stop:
        issues.append("nothing to stop doing")                                    # (2)
    for m in milestones:
        if not m.owner:
            issues.append(f"'{m.what}' has no owner")
        if not m.done_when:
            issues.append(f"'{m.what}' has no check for done")                    # (3)
    if milestones and milestones[0].by not in ("week 1", "week 2"):
        issues.append("the most urgent risk is not handled first")                # (4)
    return issues
# --8<-- [end:check]


def render() -> str:
    f = facts()
    lines = [
        "PROPOSAL: one AI platform for the retailer",
        f"Today: {f['on_path']} AI features on the golden path, {f['gap_hours']} hours of gaps,",
        f"  {f['register_gaps']} gaps in the risk register, one banned system still running.",
        f"Evidence it pays: Spoke alone nets ${f['spoke_net']:,.0f} a month on the platform.",
        f"Ask: {ASK['engineers']} engineers, ${ASK['monthly_cost']:,} a month, for {ASK['horizon']}.",
        "We will stop:", *[f"  - {x}" for x in STOP],
        "Milestones:",
    ]
    for m in MILESTONES:
        lines.append(f"  {m.by:7s} {m.what} ({m.owner})")
        lines.append(f"          done when {m.done_when}")
    issues = check(ASK, STOP, MILESTONES)
    lines.append("proposal check: " + ("ready" if not issues else "; ".join(issues)))
    return "\n".join(lines)
