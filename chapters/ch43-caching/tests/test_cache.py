from spoke_cache.prefix import PromptCache, simulate
from spoke_cache.results import AnswerCache, embedder, staleness, sweep
from spoke_errors.traffic import traffic


def test_short_prefix_is_never_cached():
    c = PromptCache()
    for t in range(3):
        c.request([("x", 300), ("y", 100)], now=t, breakpoint=0)
    assert c.read_tokens == 0 and c.write_tokens == 0


def test_hit_refreshes_ttl_and_expiry_rewrites():
    c = PromptCache(ttl_s=300)
    blocks = [("sys", 1000), ("q", 50)]
    c.request(blocks, 0, 0)
    c.request(blocks, 200, 0)
    c.request(blocks, 450, 0)  # within 300 s of the last hit
    c.request(blocks, 900, 0)  # expired
    assert c.read_tokens == 2000 and c.write_tokens == 2000


def test_layout_decides_savings():
    caches = simulate(traffic(300), per_hour=60)
    none = caches["none"].usd
    assert caches["timestamp first"].usd > none > caches["stable first"].usd * 1.5


def test_personal_questions_are_never_cached():
    c = AnswerCache(embedder(), threshold=0.5)
    c.put("Where is order 140?", "v1", "in transit")
    assert c.get("Where is order 140?", "v1") is None
    c.put("Do you ship to Alaska?", "v1", "yes")
    assert c.get("do you ship to alaska", "v1") == "yes"
    assert c.get("Do you ship to Alaska?", "v2") is None  # docs changed


def test_no_threshold_is_safe_and_useful():
    rows = sweep(embedder())
    assert all(wrong > 0 or hits <= 2 for _, hits, _, wrong, _ in rows)


def test_versioned_keys_never_serve_stale():
    s = staleness(24)
    assert s["question + doc version"] == 0 < s["question only"]
