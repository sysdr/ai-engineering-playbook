"""Photos customers send, simulated: a 32x32 wheel, sometimes damaged.

Every image shows the same object; only the damage differs, so the model
has to look at detail, not just recognize "a wheel"."""

from __future__ import annotations
import numpy as np

LABELS = ["no damage", "flat tire", "broken spoke", "bent rim"]
SIZE = 32


def _dot(img, x, y, v=1.0):
    xi, yi = int(round(x)), int(round(y))
    if 0 <= xi < SIZE and 0 <= yi < SIZE:
        img[yi, xi] = max(img[yi, xi], v)


def _line(img, x0, y0, x1, y1, steps=40):
    for t in np.linspace(0, 1, steps):
        _dot(img, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.8)


def wheel(label: str, rng: np.random.Generator) -> np.ndarray:
    img = np.zeros((SIZE, SIZE), np.float32)
    cx, cy = 15.5 + rng.uniform(-1.5, 1.5), 15.5 + rng.uniform(-1.5, 1.5)
    r, phase, wob = rng.uniform(11.5, 13.5), rng.uniform(0, 2 * np.pi), rng.uniform(0, 2 * np.pi)
    for th in np.linspace(0, 2 * np.pi, 160, endpoint=False):
        rr = r + (2.2 * np.sin(2 * th + wob) if label == "bent rim" else 0)
        x, y = cx + rr * np.cos(th), cy + rr * np.sin(th)
        if label == "flat tire":
            y = min(y, cy + r - 3.5)  # the bottom of the tire squashes flat
        _dot(img, x, y)
    broken = rng.integers(8) if label == "broken spoke" else -1
    for k in range(8):
        th = phase + k * np.pi / 4
        reach = 0.45 if k == broken else 1.0  # a snapped spoke stops halfway
        _line(img, cx, cy, cx + r * reach * np.cos(th), cy + r * reach * np.sin(th))
    img += rng.normal(0, 0.12, img.shape).astype(np.float32)  # camera noise
    return np.clip(img, 0, 1)


def dataset(n: int, seed: int = 61) -> tuple[np.ndarray, list[str]]:
    rng = np.random.default_rng(seed)
    labels = [LABELS[i % len(LABELS)] for i in range(n)]
    return np.stack([wheel(l, rng) for l in labels]), labels


def ascii_art(img: np.ndarray) -> str:
    ramp = " .:-=+*#"
    return "\n".join("".join(ramp[min(7, int(v * 8))] * 2 for v in row) for row in img[::2])
