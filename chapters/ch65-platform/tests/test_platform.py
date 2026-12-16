from spoke_platform import fleet, scaffold
from spoke_platform.lint import lint


def test_scaffold_creates_a_complete_folder(tmp_path):
    d = scaffold.new(tmp_path, "returns-helper", "support-ai")
    for f in ("feature.toml", "prompt.txt", "evals/cases.jsonl"):
        assert (d / f).exists()
    cfg = scaffold.load(d)
    assert cfg["feature"]["redaction"] is True and cfg["model"]["alias"] == "smart"


def test_starter_folder_only_lacks_eval_cases(tmp_path):
    findings = lint(scaffold.load(scaffold.new(tmp_path, "x", "team")))
    assert findings == [("evals", "3 eval cases, need 20")]


def test_raw_model_ids_and_unredacted_pii_are_flagged():
    cfg = {"feature": {"owner": "t", "data_class": "pii"}, "model": {"alias": "claude-opus-5-5"}}
    rules = {r for r, _ in lint(cfg)}
    assert {"alias", "redaction", "budget", "evals", "gate"} <= rules


def test_fleet_scorecard():
    s = fleet.scorecard()
    assert (s["compliant"], s["total"]) == (3, 8)
    assert s["hours"] == 104
    assert next(iter(s["gaps"])) == "kinds"
