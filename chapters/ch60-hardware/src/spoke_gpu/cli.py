"""spoke-gpu: what would it take to run and tune Spoke's model ourselves?"""

from __future__ import annotations
import argparse
from . import calc
from .specs import GPUS, MODELS, gpu, model


def cmd_plan(a):
    print(f"workload: {a.chats} chats at once, {a.prompt:,}-token prompts, weights in FP8 (1 byte)")
    print(f"target: at least {a.min_tok_s} tokens/s per chat, first token within 1 s\n")
    print(f"{'model':<20} {'GPU':<10} {'GPUs':>4} {'tok/s/chat':>10} {'1st token':>9} {'$/M out':>8}")
    for m in MODELS:
        best = None
        for g in GPUS:
            n = calc.min_gpus(m, g, 1.0, a.chats * (a.prompt + a.reply))
            if n is None:
                continue
            tps = calc.decode_tok_s(m, g, n, 1.0, a.chats, a.prompt + a.reply)
            ttft = calc.prefill_s(m, g, n, a.prompt)
            usd = calc.cost_per_m_tokens(tps, g, n)
            ok = tps / a.chats >= a.min_tok_s and ttft <= 1.0
            mark = " " if ok else "x"
            print(f"{m.name:<20} {g.name:<10} {n:>4} {tps / a.chats:>10.0f} {ttft:>8.2f}s {usd:>7.2f}{mark}")
            if ok and (best is None or usd < best[2]):
                best = (g.name, n, usd)
        if best:
            print(f"{'':<20} cheapest that meets the target: {best[1]} x {best[0]}, ${best[2]:.2f} per M tokens")
        print()


def cmd_train(a):
    m = model(a.model)
    g = gpu(a.gpu)
    full, lora = calc.train_memory_gb(m.params_b, m.params_b), calc.train_memory_gb(m.params_b, m.params_b * 0.005)
    hours = calc.train_gpu_hours(m.active_b, a.tokens_b, g)
    print(f"fine-tune {m.name} on {a.tokens_b:g}B tokens, {g.name} at 40% utilization")
    print(f"  memory, full fine-tune: {full:,.0f} GB -> {-(-full * 1.2 // g.mem_gb):.0f} GPUs before activations")
    print(f"  memory, LoRA (0.5% trainable): {lora:,.0f} GB -> fits on {-(-lora * 1.2 // g.mem_gb):.0f}")
    print(f"  compute (6ND): {hours:,.1f} GPU-hours, about ${hours * g.usd_hr:,.0f}")
    print(f"  (LoRA skips most weight gradients, so ~2/3 of that: ${hours * g.usd_hr * 2 / 3:,.0f})")


def cmd_check(a):
    """Apply 6ND to Chapter 52's real run and see what the CPU delivered."""
    params, tokens = 136_448, 600 * 16 * 64
    flops = 6 * params * tokens
    print(f"SpokeGPT: {params:,} params x {tokens:,} tokens x 6 = {flops:.2e} FLOPs")
    print(f"took {a.seconds:g} s on one CPU core -> {flops / a.seconds / 1e9:.1f} GFLOP/s achieved")
    h = gpu("H100 SXM")
    print(f"an H100 at 40% would need {flops / (h.bf16_tflops * 1e12 * 0.4) * 1e3:.2f} ms")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="spoke-gpu")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("plan")
    s.add_argument("--chats", type=int, default=40)
    s.add_argument("--prompt", type=int, default=3000)
    s.add_argument("--reply", type=int, default=300)
    s.add_argument("--min-tok-s", type=float, default=30)
    s = sub.add_parser("train")
    s.add_argument("--model", default="8B"); s.add_argument("--gpu", default="H100 SXM")
    s.add_argument("--tokens-b", type=float, default=0.05)
    s = sub.add_parser("check"); s.add_argument("--seconds", type=float, default=41)
    a = ap.parse_args(argv)
    {"plan": cmd_plan, "train": cmd_train, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
