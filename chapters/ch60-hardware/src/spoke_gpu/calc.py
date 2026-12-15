"""Back-of-envelope GPU math that is right to within about 2x, which is
enough to choose hardware and catch a bad plan before anyone pays for it."""

from __future__ import annotations
import math
from .specs import GPU, Model


# --8<-- [start:memory]
def weights_gb(m: Model, bytes_per_param: float) -> float:
    return m.params_b * bytes_per_param  # (1) every expert must be resident, used or not


def kv_gb(m: Model, tokens: int, bytes_per: float = 2) -> float:
    return 2 * m.layers * m.kv_heads * m.head_dim * tokens * bytes_per / 1e9  # (2) K and V, per token


def fits(m: Model, g: GPU, n_gpus: int, bytes_per_param: float,
         tokens_in_flight: int) -> bool:
    need = weights_gb(m, bytes_per_param) + kv_gb(m, tokens_in_flight)
    return need * 1.1 <= g.mem_gb * n_gpus  # (3) ~10% for activations and the runtime
# --8<-- [end:memory]


# --8<-- [start:speed]
def decode_tok_s(m: Model, g: GPU, n_gpus: int, bytes_per_param: float,
                 batch: int, ctx: int,
                 mfu: float = 0.4, mbu: float = 0.7) -> float:
    """Tokens per second for the whole batch, during generation."""
    touched = min(m.params_b, m.active_b * batch)  # MoE: a big batch wakes most experts
    bytes_step = touched * 1e9 * bytes_per_param + kv_gb(m, batch * ctx) * 1e9  # (1) read once per step
    t_mem = bytes_step / (g.bw_tbs * 1e12 * n_gpus * mbu)
    flops = g.fp8_tflops if bytes_per_param <= 1 and g.fp8_tflops else g.bf16_tflops
    t_compute = 2 * m.active_b * 1e9 * batch / (flops * 1e12 * n_gpus * mfu)  # (2) 2 FLOPs per param per token
    return batch / max(t_mem, t_compute)  # (3) whichever wall you hit first
# --8<-- [end:speed]


def prefill_s(m: Model, g: GPU, n_gpus: int, prompt_tokens: int, mfu: float = 0.4) -> float:
    return 2 * m.active_b * 1e9 * prompt_tokens / (g.bf16_tflops * 1e12 * n_gpus * mfu)


# --8<-- [start:train]
def train_gpu_hours(params_b: float, tokens_b: float, g: GPU, mfu: float = 0.4) -> float:
    return 6 * params_b * 1e9 * tokens_b * 1e9 / (g.bf16_tflops * 1e12 * mfu) / 3600  # 6ND


def train_memory_gb(params_b: float, trainable_b: float) -> float:
    """bf16 weights, plus grads, fp32 master copy and Adam moments for what trains."""
    return params_b * 2 + trainable_b * (2 + 4 + 8)
# --8<-- [end:train]


def min_gpus(m: Model, g: GPU, bytes_per_param: float, tokens_in_flight: int) -> int | None:
    for n in (1, 2, 4, 8):
        if fits(m, g, n, bytes_per_param, tokens_in_flight):
            return n
    return None


def cost_per_m_tokens(tok_s: float, g: GPU, n: int) -> float:
    return g.usd_hr * n / (tok_s * 3600) * 1e6 if tok_s else math.inf
