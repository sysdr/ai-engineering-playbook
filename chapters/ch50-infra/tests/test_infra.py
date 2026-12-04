import re
import time
from pathlib import Path

from fastapi.testclient import TestClient
from playbook import llm
from spoke_infra.app import create_app
from spoke_infra.capacity import monthly_cost, replicas, tokens_per_minute
from spoke_infra.report import checks


def boom(_):
    raise RuntimeError("provider 503")


def test_provider_outage_keeps_pods_alive_and_ready():
    with llm.use(llm.FakeLLM(boom)), TestClient(create_app()) as c:
        for _ in range(6):
            assert c.post("/chat", json={"message": "hi"}).json()["degraded"]
        assert c.get("/healthz").status_code == 200
        r = c.get("/readyz")
        assert r.status_code == 200 and r.json()["breaker"] == "open"


def test_draining_pod_is_not_ready():
    app = create_app()
    with TestClient(app) as c:
        app.state.spoke["draining"] = True
        assert c.get("/readyz").status_code == 503 and c.get("/healthz").status_code == 200


def test_missing_prompt_fails_at_start():
    try:
        with TestClient(create_app(version="v404")):
            raise AssertionError("started without a prompt")
    except FileNotFoundError:
        pass


def test_sizing():
    assert replicas(480)[0] == 2  # small traffic still gets two
    assert replicas(48_000)[0] > replicas(4_800)[0]
    assert tokens_per_minute(4_800) > 800_000


def test_api_wins_at_spoke_scale_and_gpus_win_at_millions():
    small, big = monthly_cost(30_000), monthly_cost(10_000_000)
    assert small["API"] < small["serverless H100"] < small["dedicated H100"]
    assert big["serverless H100"] < big["API"] and big["dedicated H100"] < big["API"]
    assert small["cold starts"] > 100 * big["cold starts"]


def test_dockerfile_basics():
    text = (Path(__file__).parents[1] / "Dockerfile").read_text()
    assert "USER spoke" in text and "HEALTHCHECK" in text and "--frozen" in text
    assert not re.search(r"(API_KEY|SECRET|TOKEN)=", text)


def test_capstone_report_all_pass():
    t0 = time.time()
    rows = checks()
    assert all(ok for *_, ok in rows), [r for r in rows if not r[2]]
    assert len(rows) == 13 and time.time() - t0 < 60
