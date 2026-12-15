"""Accelerators and model shapes. Specs are vendor dense (no sparsity)
peaks; prices are median list prices per GPU-hour across cloud providers,
checked December 2026. Prices move monthly: re-check before you buy."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class GPU:
    name: str
    mem_gb: float
    bw_tbs: float  # memory bandwidth, TB/s
    bf16_tflops: float
    fp8_tflops: float
    usd_hr: float


GPUS = [
    GPU("L40S", 48, 0.864, 362, 733, 2.48),
    GPU("A100 80GB", 80, 2.0, 312, 0, 2.19),  # no FP8 tensor cores
    GPU("H100 SXM", 80, 3.35, 989, 1979, 4.45),
    GPU("H200", 141, 4.8, 989, 1979, 5.40),
    GPU("MI300X", 192, 5.3, 1307, 2615, 4.73),
    GPU("B200", 180, 8.0, 2250, 4500, 8.99),
    GPU("B300", 288, 8.0, 2250, 4500, 9.90),
]


@dataclass(frozen=True)
class Model:
    name: str
    params_b: float  # total parameters, billions (all experts for MoE)
    active_b: float  # parameters used per token
    layers: int
    kv_heads: int
    head_dim: int


MODELS = [
    Model("8B dense", 8.0, 8.0, 32, 8, 128),  # Llama 3.1 8B shape
    Model("70B dense", 70.6, 70.6, 80, 8, 128),  # Llama 3.3 70B shape
    Model("120B MoE, 5B active", 117.0, 5.1, 36, 8, 64),  # gpt-oss-120b shape
]


def gpu(name: str) -> GPU:
    return next(g for g in GPUS if g.name == name)


def model(name: str) -> Model:
    return next(m for m in MODELS if m.name.startswith(name))
