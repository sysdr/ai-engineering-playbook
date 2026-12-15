import pytest
from spoke_research.bet import IDEAS, Idea, ev_staged, ev_straight, rank
from spoke_research.brief import BRIEFS, check


def test_brief_checks():
    issues = {b.idea: check(b) for b in BRIEFS}
    assert issues["contextual retrieval"] == [] and issues["distilled router"] == []
    assert "no kill criteria" in issues["long context, no RAG"]
    assert any("self_hosted_models" in x for x in issues["speculative decoding"])


def test_staging_rescues_an_uncertain_big_bet():
    voice = next(i for i in IDEAS if i.name == "voice channel")
    assert ev_straight(voice) < 0 < ev_staged(voice)


def test_staged_value_never_below_minus_spike():
    bad = Idea("bad", 0.05, 10_000, 50_000, 3_000)
    assert ev_staged(bad) == pytest.approx(-3_000)


def test_calls():
    calls = {r["idea"]: r["call"] for r in rank()}
    assert calls == {"contextual retrieval": "build now", "voice channel": "spike first",
                     "distilled router": "build now", "speculative decoding": "drop",
                     "long context, no RAG": "drop"}
