import numpy as np
from spoke_gpt import base, model
from spoke_gpt.tensor import no_grad
from spoke_serve import batching, kv, quantize


def test_cached_step_matches_the_full_forward_pass():
    tok, p, cfg = base.load_base()
    ids = tok.encode("Free shipping on orders over $50")
    cache = [{} for _ in range(cfg.layers)]
    steps = [kv.step(p, cfg, t, i, cache) for i, t in enumerate(ids)]
    with no_grad():
        full = model.forward(p, np.array([ids]), cfg).data[0]
    np.testing.assert_allclose(np.array(steps), full, atol=1e-3)


def test_cached_generation_equals_plain_greedy_generation():
    tok, p, cfg = base.load_base()
    ids = tok.encode("To book a repair,")
    assert kv.generate_cached(p, cfg, ids, 20) == model.generate(p, cfg, ids, 20, temperature=0)


def test_cache_grows_linearly_with_tokens():
    _, _, cfg = base.load_base()
    assert kv.cache_bytes(cfg, 64) == 2 * kv.cache_bytes(cfg, 32)


def test_continuous_batching_beats_static_on_the_same_work():
    reqs = batching.workload(n=200, rate=8)
    s = batching.report(batching.simulate(reqs, 16, continuous=False))
    c = batching.report(batching.simulate(reqs, 16, continuous=True))
    assert c["tok_s"] > s["tok_s"] and c["p50"] < s["p50"]


def test_every_request_finishes_with_its_tokens():
    reqs = batching.simulate(batching.workload(n=50), 4, continuous=True)
    assert all(r.done > r.start >= r.arrive for r in reqs)


def test_int8_is_close_and_about_four_times_smaller():
    w = np.random.default_rng(0).normal(0, 0.02, (64, 256)).astype(np.float32)
    q, s = quantize.int8(w)
    assert np.abs(q * s - w).max() <= np.abs(w).max(0).max() / 254 + 1e-6
    _, p, _ = base.load_base()
    before = sum(t.data.size * 4 for t in p.values())
    assert 3 < before / quantize.quantize_model(p, 8) < 4
