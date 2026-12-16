"""The golden-path linter: the same rules for every AI feature, run in CI."""

from __future__ import annotations

RAW_MODEL_PREFIXES = ("claude-", "gpt-", "gemini-", "anthropic/", "openai/")
HOURS = {"owner": 1, "alias": 2, "budget": 1, "redaction": 16, "evals": 12, "kinds": 4,
         "gate": 2, "prompt": 2}            # rough hours to fix each gap after launch


# --8<-- [start:lint]
def lint(cfg: dict) -> list[tuple[str, str]]:
    f, feat = [], cfg.get("feature", {})
    if not feat.get("owner"):
        f.append(("owner", "no owning team"))
    alias = cfg.get("model", {}).get("alias", "")
    if not alias or alias.startswith(RAW_MODEL_PREFIXES):
        f.append(("alias", f"model {alias!r} is not a gateway alias"))          # (1)
    if not cfg.get("budget", {}).get("usd_per_month"):
        f.append(("budget", "no monthly budget"))
    if feat.get("data_class") == "pii" and not feat.get("redaction"):
        f.append(("redaction", "personal data without redaction"))              # (2)
    ev, cases = cfg.get("evals", {}), cfg.get("cases", [])
    if len(cases) < ev.get("min_cases", 20):
        f.append(("evals", f"{len(cases)} eval cases, need {ev.get('min_cases', 20)}"))
    kinds = {c.get("kind") for c in cases}
    if not {"normal", "out_of_scope", "adversarial"} <= kinds:
        f.append(("kinds", "eval cases miss out-of-scope or adversarial inputs"))  # (3)
    if not ev.get("pass_rate"):
        f.append(("gate", "no pass-rate gate"))
    if not cfg.get("has_prompt", True):
        f.append(("prompt", "prompt not in the repository"))
    return f
# --8<-- [end:lint]
