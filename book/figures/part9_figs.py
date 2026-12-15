"""Part IX figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part9_figs.py      # writes book/figures/part9/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from part6_figs import bar, dot, hbars, line, note, poly  # noqa: E402,F401
from part1_figs import axes  # noqa: E402

OUT = HERE / "part9"
FIGS = {}


def fig(name):
    def deco(f):
        FIGS[name] = f
        return f
    return deco


def pieces(x, y, parts, acc=(), size=10, h=26, pad=10):
    """A row of token boxes; returns svg and the x after the last box."""
    o = ""
    for i, p in enumerate(parts):
        w = len(p) * size * FS * 0.62 + pad
        a = i in acc
        o += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{ACCENT_BG if a else "#FFFFFF"}" '
              f'stroke="{ACCENT if a else INK}" stroke-width="1.2"/>')
        o += text(x + w / 2, y + h / 2 + 0.5, p.replace(" ", "␣"), size, 500, INK, family=MONO)
        x += w + 4
    return o, x



def _src(folder):
    for p in (HERE.parents[1] / "chapters" / folder / "src",
              HERE.parents[1] / "packages" / "playbook" / "src"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


# ---------------------------------------------------------------- Chapter 77
@fig("fig77-1")
def f77_1():
    W, H = 1000, 330
    o = head(W, H)
    stages = [("screen", "30 min", "can you explain your work?"),
              ("coding", "45-60 min", "clean, tested code under time"),
              ("AI system design", "45-60 min", "size, design, evals, failure"),
              ("depth", "45 min", "LLMs, retrieval, agents"),
              ("project deep dive", "45 min", "numbers you moved, and why"),
              ("product and team", "45 min", "judgment, tradeoffs, ownership")]
    for i, (t, dur, sig) in enumerate(stages):
        x = 15 + i * 163
        o += text(x + 75, 28, dur, 9, 600, MUTED)
        o += node(x, 40, 150, 56, t, accent=i in (2, 4), size=10.5)
        o += text(x + 75, 116, sig.split(", ")[0] if len(sig) > 28 else sig, 9, 500, INK)
        if len(sig) > 28:
            o += text(x + 75, 132, ", ".join(sig.split(", ")[1:]), 9, 500, INK)
        if i < 5:
            o += path([(x + 150, 68), (x + 163, 68)], muted=True)
    o += text(20, 180, "WHAT EACH STAGE IS REALLY CHECKING", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (t, sub) in enumerate([("evidence", "links and numbers, not adjectives"),
                                  ("judgment", "what you chose not to build"),
                                  ("measurement", "evals before opinions"),
                                  ("communication", "simple words, in order")]):
        o += node(15 + i * 246, 196, 230, 64, t, sub, size=10.5, accent=True)
    o += text(500, 300, "Every part of this book ends in something you can show for one of these.", 10, 500,
              INK)
    return o + "</svg>"


@fig("fig77-2")
def f77_2():
    W, H = 1000, 300
    o = head(W, H)
    _src("ch77-hiring-map")
    from spoke_hire.mapping import gap_plan, read_posting
    import pathlib
    text_ = (HERE.parents[1] / "chapters/ch77-hiring-map/postings/ai-engineer.txt").read_text()
    plan = gap_plan(read_posting(text_))
    cols = {"must": [], "nice": []}
    for skill, st, _ in plan:
        cols["must" if skill.endswith("(must)") else "nice"].append((skill.rsplit(" (", 1)[0], st))
    o += text(20, 24, "MUST HAVE", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (sk, st) in enumerate(cols["must"]):
        x = 15 + (i % 5) * 150
        y = 38 + (i // 5) * 62
        o += node(x, y, 140, 50, sk, st, accent=st == "proven", dashed=st == "missing", size=9.5)
    o += text(20, 184, "NICE TO HAVE", 9, 600, MUTED, anchor="start", spacing="1")
    for i, (sk, st) in enumerate(cols["nice"]):
        o += node(15 + i * 150, 198, 140, 50, sk, st, accent=st == "proven", dashed=st == "missing",
                  size=9.5)
    o += group(780, 38, 205, 210, "READING IT")
    for i, (t, col) in enumerate([("solid blue: proven", ACCENT), ("link and a number", INK), ("", INK),
                                  ("solid: claimed", INK), ("add a link, a number", INK), ("", INK),
                                  ("dashed: missing", INK), ("study, then build", INK)]):
        o += text(798, 74 + i * 21, t, 9.5, 700 if i % 3 == 0 else 500, col, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    steps = ["What they test", "System design", "Coding rounds", "Portfolio"]
    for i, s in enumerate(steps):
        x = 4 + i * 190
        o += node(x, 44, 165, 52, s, accent=True, size=11)
        if i < len(steps) - 1:
            o += path([(x + 165, 70), (x + 190, 70)], accent=True)
    return o + "</svg>"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:]
    import xml.etree.ElementTree as ET
    for name, f in FIGS.items():
        if not only or any(name.startswith(p) for p in only):
            svg = f()
            ET.fromstring(svg)
            (OUT / f"{name}.svg").write_text(svg)
    print(len(FIGS), "figures")
