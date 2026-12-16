"""A risk register as data: each risk has a score, an owner and a control, or it is a gap."""

from __future__ import annotations

from dataclasses import dataclass

from .classify import classify


@dataclass
class Risk:
    system: str
    risk: str
    likelihood: int       # 1 rare .. 5 almost certain
    impact: int           # 1 minor .. 5 severe
    owner: str = ""
    control: str = ""

    @property
    def score(self) -> int:
        return self.likelihood * self.impact


REGISTER = [
    Risk("spoke-chat", "wrong refund policy stated to a customer", 3, 3, "support-ai",
         "eval gate on 120 policy cases (Ch. 39)"),
    Risk("spoke-chat", "prompt injection triggers a refund", 2, 4, "support-ai",
         "scoped agent tokens and approval over $200 (Ch. 66)"),
    Risk("spoke-chat", "customer data sent to a provider unredacted", 2, 5, "support-ai",
         "redaction before the gateway (Ch. 49)"),
    Risk("bike-finance", "approval rates differ by gender or age", 3, 5, "risk-analytics", ""),
    Risk("bike-finance", "applicant cannot get a reason for a refusal", 4, 4, "", ""),
    Risk("cv-screen", "ranking penalizes career gaps", 3, 4, "people-ops", ""),
    Risk("lifestyle-images", "generated photos not marked as AI-made", 4, 2, "", ""),
    Risk("store-mood-cam", "banned practice in use", 5, 5, "retail-ops", ""),
    Risk("hr-policy-bot", "wrong answer on parental leave", 3, 3, "", ""),
    Risk("fraud-check", "legitimate payments blocked", 3, 2, "payments", "weekly review of blocks"),
]


# --8<-- [start:gaps]
def gaps(register: list[Risk], systems: dict) -> list[str]:
    out = []
    covered = {r.system for r in register}
    for name, s in systems.items():
        tier, _ = classify(s)
        if tier != "minimal" and name not in covered:
            out.append(f"{name}: {tier} system with no risks registered")         # (1)
    for r in sorted(register, key=lambda r: -r.score):
        if not r.owner:
            out.append(f"{r.system}: '{r.risk}' has no owner")
        if r.score >= 12 and not r.control:
            out.append(f"{r.system}: '{r.risk}' scores {r.score} with no control")  # (2)
    return out
# --8<-- [end:gaps]
