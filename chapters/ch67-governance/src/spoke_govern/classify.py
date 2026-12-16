"""A first-pass EU AI Act classification. A lawyer confirms it; code makes it repeatable."""

from __future__ import annotations

# Dates as of December 2026. The omnibus deal of May 2026 moved the Annex III date;
# check the Official Journal before relying on any of them.
DATES = {"prohibited": "2 Feb 2025", "high-risk": "2 Dec 2027",
         "transparency": "2 Aug 2026", "minimal": "none"}

ANNEX_III = {"employment": "Annex III 4(a): recruitment and selection",
             "creditworthiness": "Annex III 5(b): credit scoring of natural persons",
             "education": "Annex III 3: access to and assessment in education",
             "essential_services": "Annex III 5(a): public benefits and services"}


# --8<-- [start:classify]
def classify(s: dict) -> tuple[str, str]:
    if s.get("emotion_recognition") in ("workplace", "education"):
        return "prohibited", "Art. 5(1)(f): emotion recognition at work"          # (1)
    if s.get("domain") in ANNEX_III:
        return "high-risk", ANNEX_III[s["domain"]]
    if s.get("domain") == "fraud":
        return "minimal", "Annex III 5(b) excludes financial fraud detection"     # (2)
    duties = []
    if s.get("talks_to_people"):
        duties.append("Art. 50(1): tell people they are talking to an AI")
    if s.get("synthetic_media"):
        duties.append("Art. 50(2): mark generated images as AI-made")             # (3)
    if duties:
        return "transparency", "; ".join(duties)
    return "minimal", "no specific duties; voluntary codes apply"
# --8<-- [end:classify]


DUTIES = {
    ("high-risk", "provider"): ["risk management system", "data governance", "technical docs",
                                "logging", "human oversight design", "accuracy and robustness",
                                "conformity assessment and CE marking", "EU database entry"],
    ("high-risk", "deployer"): ["use as instructed", "human oversight by trained staff",
                                "keep logs 6 months", "inform affected workers and people"],
    ("prohibited", "deployer"): ["stop using it"],
    ("prohibited", "provider"): ["stop placing it on the market"],
}


def duties(s: dict) -> list[str]:
    tier, _ = classify(s)
    d = list(DUTIES.get((tier, s["role"]), []))
    if tier == "high-risk" and s.get("domain") == "creditworthiness":
        d.append("fundamental rights impact assessment (Art. 27)")                # (4)
    return d
