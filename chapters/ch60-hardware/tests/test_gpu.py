from spoke_gpu import calc
from spoke_gpu.specs import GPUS, gpu, model


def test_weights_scale_with_bytes_per_param():
    m = model("70B")
    assert calc.weights_gb(m, 2) == 2 * calc.weights_gb(m, 1) == 2 * 70.6


def test_kv_cache_for_an_8b_model_is_128_kb_per_token_in_bf16():
    assert abs(calc.kv_gb(model("8B"), 1) * 1e9 - 131072) < 1


def test_a_70b_model_in_bf16_does_not_fit_one_h100():
    assert not calc.fits(model("70B"), gpu("H100 SXM"), 1, 2, 0)
    assert calc.min_gpus(model("70B"), gpu("H100 SXM"), 2, 0) == 2


def test_single_stream_decode_is_memory_bound():
    m, g = model("8B"), gpu("H100 SXM")
    one = calc.decode_tok_s(m, g, 1, 2, batch=1, ctx=1000)
    assert 100 < one < 300  # ~16 GB read per token at ~2.3 TB/s effective
    assert calc.decode_tok_s(m, g, 1, 2, batch=32, ctx=1000) > 10 * one  # batching is nearly free


def test_moe_memory_follows_total_params_but_single_stream_speed_follows_active():
    moe, dense = model("120B"), model("8B")
    g = gpu("B200")
    assert calc.weights_gb(moe, 1) > 10 * calc.weights_gb(dense, 1)
    assert calc.decode_tok_s(moe, g, 1, 1, 1, 1000) > calc.decode_tok_s(dense, g, 1, 1, 1, 1000)


def test_six_nd():
    h = gpu("H100 SXM")
    assert abs(calc.train_gpu_hours(1, 1, h, mfu=1.0) - 6e18 / (h.bf16_tflops * 1e12) / 3600) < 1e-9


def test_specs_are_sane():
    assert all(g.bw_tbs > 0 and g.mem_gb >= 48 and g.usd_hr > 0 for g in GPUS)
