import pathlib

from spoke_hire.mapping import gap_plan, read_posting, readiness, status

POSTINGS = pathlib.Path(__file__).resolve().parents[1] / "postings"


def test_reads_requirements_and_nice_to_haves():
    p = read_posting((POSTINGS / "ai-engineer.txt").read_text())
    assert "rag" in p["must"] and "security" in p["must"] and "fine-tuning" in p["nice"]
    assert not set(p["must"]) & set(p["nice"])


def test_status_needs_link_and_number():
    assert status("rag") == "proven" and status("llmops") == "claimed"
    assert status("security") == "missing" and status("voice") == "missing"


def test_plan_puts_missing_must_haves_first():
    p = read_posting((POSTINGS / "ai-engineer.txt").read_text())
    plan = gap_plan(p)
    assert plan[0][1] == "missing" and plan[0][0].endswith("(must)")
    assert round(readiness(p), 2) == 0.56
