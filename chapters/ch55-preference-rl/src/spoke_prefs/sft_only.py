"""The plain alternative: fine-tune on the corrected answers alone."""

from spoke_tune.sft import sft


def train_sft(p, cfg, tok, pairs, steps: int = 150) -> float:
    return sft(p, cfg, tok, pairs, steps=steps, bs=16, lr=3e-4)
