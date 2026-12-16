"""Cover art for the whole book: one solid isometric slab per part, stacked from
Part I at the bottom to Part IX at the top, in the part colors used inside the book.
Drawn for a pure white page. Render with book/render_cover.sh."""

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from chapters import PARTS  # noqa: E402

MONO = "IBM Plex Mono, monospace"
FONT = "IBM Plex Sans, sans-serif"


def shade(hex_color: str, k: float) -> str:
    """Mix toward black (k < 0) or white (k > 0)."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    t = 0 if k < 0 else 255
    a = abs(k)
    return "#" + "".join(f"{round(c + (t - c) * a):02X}" for c in (r, g, b))


def cover() -> str:
    W, H = 1100, 820
    cx, base = 320, 626
    dx, dy, step, thick = 290, 140, 58, 26
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">'
    o += f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
    for i, (pid, title, lv, col, _) in enumerate(PARTS):
        y = base - i * step
        top = [(cx, y - dy), (cx + dx, y), (cx, y + dy), (cx - dx, y)]
        left = [(cx - dx, y), (cx, y + dy), (cx, y + dy + thick), (cx - dx, y + thick)]
        right = [(cx, y + dy), (cx + dx, y), (cx + dx, y + thick), (cx, y + dy + thick)]
        poly = lambda pts: "M" + " L".join(f"{a} {b}" for a, b in pts) + " Z"
        o += f'<path d="{poly(left)}" fill="{shade(col, -0.18)}"/>'
        o += f'<path d="{poly(right)}" fill="{shade(col, -0.32)}"/>'
        o += f'<path d="{poly(top)}" fill="{col}" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>'
        # label at the slab's right corner: level tag and part number
        lx, ly = cx + dx + 26, y + thick / 2 + 6
        o += f'<line x1="{cx + dx + 6}" y1="{ly - 5}" x2="{lx - 6}" y2="{ly - 5}" stroke="{col}" stroke-width="1.6"/>'
        o += (f'<text x="{lx}" y="{ly}" font-size="17" font-weight="700" fill="{col}" font-family="{MONO}">{lv}</text>'
              f'<text x="{lx + 82}" y="{ly}" font-size="15" font-weight="500" fill="#475569">'
              f'Part {pid} · {title}</text>')
    # the top plate carries a small system: four nodes and their links, in white line art
    y = base - (len(PARTS) - 1) * step
    nodes = [(-110, 0), (0, -55), (110, 0), (0, 55)]
    o += (f'<path d="M{cx - 110} {y} L{cx} {y - 55} L{cx + 110} {y} L{cx} {y + 55} Z M{cx - 110} {y} L{cx + 110} {y}" '
          f'fill="none" stroke="#FFFFFF" stroke-width="2.2" opacity=".9"/>')
    for px, py in nodes:
        o += f'<circle cx="{cx + px}" cy="{y + py}" r="11" fill="#FFFFFF"/>'
    return o + "</svg>"


if __name__ == "__main__":
    (HERE / "cover-book.svg").write_text(cover())
    print("ok")
