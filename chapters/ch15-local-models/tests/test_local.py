import pytest
from playbook import llm
from spoke_local import compare, memory, report
from spoke_local.backend import LocalBackend
from spoke_local.stub import serve


@pytest.fixture
def server():
    url, srv = serve(lambda msgs: "chain drops are usually the limit screws")
    yield url
    srv.shutdown()


def test_backend_speaks_openai_compatible_http(server):
    with llm.use(LocalBackend(server)):
        r = llm.complete("anything", "system", "why does my chain drop?")
        streamed = "".join(llm.stream("anything", "system", "again"))
    assert r.text.startswith("chain drops") and r.cost == 0.0 and r.output_tokens == 7
    assert streamed == r.text


def test_memory_matches_the_hand_calculation():
    m = memory.memory_gb(memory.SHAPES[1], bits=4, context=8192)
    assert m["weights"] == pytest.approx(4.2) and m["kv"] == pytest.approx(1.07, abs=0.01)


def test_kv_cache_grows_with_users_and_context():
    s = memory.SHAPES[1]
    assert memory.memory_gb(s, 4, 32768, users=4)["kv"] == pytest.approx(16 * memory.memory_gb(s, 4, 8192)["kv"])


def test_breakeven_for_spoke_is_far_above_its_volume():
    assert compare.breakeven(150, 0.10, 0.50, 500, 20) == pytest.approx(2_500_000)


def test_local_14b_clears_the_triage_bar_and_8b_does_not():
    t = compare.triage_table()
    assert t["local-14b-q4"]["acc"] >= 0.9 > t["local-8b-q4"]["acc"]


def test_capstone_report_passes(capsys):
    assert report.report()
    assert capsys.readouterr().out.count("PASS") == 8
