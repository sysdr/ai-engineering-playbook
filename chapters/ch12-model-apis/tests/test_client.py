import pytest
from playbook import llm
from spoke_client.client import BadRequest, Cache, Client, Ledger, RateLimited, retryable
from spoke_client.demo import run
from spoke_client.flaky import VirtualClock
from spoke_client.prices import cost


class Script:
    """A backend that raises or answers from a script, one step per call."""

    def __init__(self, *steps):
        self.steps, self.models = list(steps), []

    def complete(self, model, msgs, max_tokens, temperature):
        self.models.append(model)
        step = self.steps.pop(0)
        if isinstance(step, Exception):
            raise step
        return llm.Reply(step, 100, 20)


def make(**kw):
    clock = VirtualClock()
    return Client(clock=clock, sleep=clock.sleep, ledger=Ledger(), **kw), clock


def test_retries_then_succeeds_and_honors_retry_after():
    c, clock = make()
    with llm.use(Script(RateLimited(retry_after=2.0), "ok")):
        assert c.complete("s", "u", feature="t") == "ok"
    assert clock() >= 2.0 and c.ledger.rows[0]["attempts"] == 2


def test_bad_request_is_not_retried_or_fallen_back():
    c, _ = make()
    backend = Script(BadRequest("prompt too long"), "never")
    with llm.use(backend), pytest.raises(BadRequest):
        c.complete("s", "u", feature="t")
    assert backend.models == ["smart"]


def test_falls_back_after_retries_run_out():
    c, _ = make(retries=1)
    with llm.use(Script(TimeoutError(), TimeoutError(), "small model answer")) as b:
        assert c.complete("s", "u", feature="t") == "small model answer"
    assert b.models == ["smart", "smart", "fast"] and c.ledger.rows[0]["model"] == "fast"


def test_breaker_skips_a_down_model():
    r = run("+breaker", outage=True)
    assert r["ok"] == 1.0 and r["provider_calls"] < run("retries", outage=True)["provider_calls"] / 3


def test_cache_hit_costs_nothing_and_skips_the_provider():
    c, _ = make(cache=Cache())
    with llm.use(Script("first")) as b:
        c.complete("s", "u", feature="t")
        assert c.complete("s", "u", feature="t") == "first"
    assert len(b.models) == 1 and c.ledger.rows[1]["cached"] and c.ledger.rows[1]["cost"] == 0


def test_cache_key_changes_with_anything_that_changes_the_answer():
    k = Cache.key("smart", "s", "u", 400)
    assert k != Cache.key("fast", "s", "u", 400) != Cache.key("smart", "s2", "u", 400)


def test_provider_exception_names_are_retryable():
    RateLimitError = type("RateLimitError", (Exception,), {})
    assert retryable(RateLimitError()) and not retryable(ValueError())


def test_stream_records_time_to_first_token():
    c, _ = make()
    with llm.use(llm.FakeLLM(lambda m: "chain drops are usually the limit screws")):
        text = "".join(c.stream("s", "u", feature="t"))
    assert text.startswith("chain") and c.ledger.rows[0]["ttft"] is not None


def test_cost_uses_december_2026_prices():
    assert cost("smart", 1_000_000, 0) == 2.0 and cost("fast", 0, 1_000_000) == 0.5
