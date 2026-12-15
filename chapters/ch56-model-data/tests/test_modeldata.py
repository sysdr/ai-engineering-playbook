import random
import numpy as np
from playbook import llm
from spoke_tune import tickets
from spoke_modeldata import contam, dedup, synth


def test_vary_keeps_the_key_words_and_is_seeded():
    t = "can I return a saddle I opened?"
    a, b = synth.vary(t, random.Random(1)), synth.vary(t, random.Random(1))
    assert a == b and "saddle" in a


def test_llm_variants_go_through_playbook_llm():
    fake = llm.FakeLLM(lambda msgs: "- where's my bike\n- bike still not here\n- no bike yet")
    with llm.use(fake):
        out = synth.llm_variants("any-model", "where is order SC-1?", "order", n=2)
    assert out == ["where's my bike", "bike still not here"]
    assert "order" in fake.calls[0][0]["content"]


def test_minhash_estimates_jaccard():
    a = "my chain skips on the smallest cog every time I shift up"
    b = "my chain skips on the smallest cog every time I shift down"
    sa, sb = dedup.signature(dedup.shingles(a), 256), dedup.signature(dedup.shingles(b), 256)
    assert abs(np.mean(sa == sb) - dedup.jaccard(a, b)) < 0.15


def test_near_duplicates_ignore_order_numbers_but_keep_different_tickets():
    texts = ["where is order SC-11111?", "where is order SC-22222?", "how do I reset my password"]
    assert dedup.near_duplicates(texts) == {1}


def test_exact_ngrams_miss_a_typo_and_character_grams_catch_it():
    test = ["can the cassette get here by Friday"]
    leaked = [("can the acssette get here by Friday", "shipping")]
    clean, removed = contam.decontaminate(leaked, test, n=5)
    assert removed == []
    clean, removed = contam.fuzzy_decontaminate(clean, test)
    assert removed == leaked


def test_decontamination_keeps_training_wording():
    train = tickets.make(400, "train")
    test = [t for t, _ in tickets.make(200, "test")]
    clean, removed = contam.decontaminate(train, test)
    clean, removed2 = contam.fuzzy_decontaminate(clean, test)
    assert len(removed) + len(removed2) < 0.02 * len(train)
