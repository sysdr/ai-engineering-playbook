"""Part VIII figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part8_figs.py      # writes book/figures/part8/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from part6_figs import bar, dot, hbars, line, note, poly  # noqa: E402,F401
from part1_figs import axes  # noqa: E402

OUT = HERE / "part8"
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


# ---------------------------------------------------------------- Chapter 72
@fig("fig72-1")
def f72_1():
    W, H = 1000, 330
    o = head(W, H)
    _src("ch72-problem")
    from spoke_problem.check import candidates, value
    zero, sc = 600, 0.15
    o += text(20, 22, "NET VALUE PER SHOP PER MONTH: LIKELY AND WORST CASE", 9, 600, MUTED,
              anchor="start", spacing="1")
    o += line(zero, 40, zero, 290, INK, 1.2)
    for k in (-2000, -1000, 0, 500):
        o += text(zero + k * sc, 305, ("−$" if k < 0 else "$") + f"{abs(k):,}", 9, 500, MUTED)
    for i, c in enumerate(candidates()):
        v = value(c)
        y = 55 + i * 60
        o += text(20, y + 14, c.name, 10.5, 600, INK, anchor="start")
        o += text(20, y + 32, f"{c.right}/20 right, {c.per_week:g} a week", 9, 500, MUTED, anchor="start")
        a, b = sorted((zero + v["net"] * sc, zero))
        o += bar(a, y + 4, max(b - a, 2), 22, accent=v["call"] == "build", hatch=v["net"] < 0)
        lo = zero + v["net_low"] * sc
        o += line(lo, y + 15, zero + v["net"] * sc, y + 15, INK, 1.2, dashed=True)
        o += dot(lo, y + 15, 3.5, INK)
        o += text(800, y + 15, v["call"], 10, 700, ACCENT if v["call"] == "build" else MUTED,
                  anchor="start")
    o += note(760, 305, "dot: worst case from 20 examples", MUTED, 9, anchor="start")
    return o + "</svg>"


@fig("fig72-2")
def f72_2():
    W, H = 1000, 300
    o = head(W, H)
    _src("ch72-problem")
    from spoke_problem.check import run_intake
    r = run_intake()
    for i, (msg, want, got) in enumerate(r["rows"]):
        x = 15 + (i % 10) * 97
        y = 20 + (i // 10) * 62
        ok = got == want or (want == "inspect" and got == "needs a look")
        o += node(x, y, 88, 50, want.replace("bottom ", ""), got if not ok else "", accent=ok,
                  dashed=not ok, size=9.5 if len(want) < 12 else 8.5)
    o += text(20, 170, "THE THREE MISSES", 9, 600, MUTED, anchor="start", spacing="1")
    misses = [("“Creaking from the pedal area...”", "said: needs a look", "safe: staff decide"),
              ("“Handlebars knock when I brake hard.”", "said: brakes", "fooled by one word"),
              ("“Spokes keep breaking on the rear wheel.”", "said: brakes", "fooled by a misspelling rule")]
    for i, (m, said, why) in enumerate(misses):
        x = 15 + i * 330
        o += node(x, 185, 310, 80, m, f"{said} · {why}", dashed=True, size=9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 73
@fig("fig73-1")
def f73_1():
    W, H = 1000, 320
    o = head(W, H)
    o += text(20, 24, "A SPEC SENTENCE", 9, 600, MUTED, anchor="start", spacing="1")
    o += node(15, 40, 280, 80, "“If the job is unclear,", "ask one question instead of guessing.”",
              size=11)
    o += path([(295, 80), (340, 80)], accent=True)
    o += text(345, 24, "BECOMES THREE CASES", 9, 600, MUTED, anchor="start", spacing="1")
    cases = ["Clicking noise somewhere when I ride.", "It's making a weird sound.",
             "Something feels off with my bike."]
    for i, c in enumerate(cases):
        o += node(340, 40 + i * 58, 330, 46, c, size=9.5)
        o += path([(670, 63 + i * 58), (710, 63 + i * 58)], accent=True)
        o += node(710, 40 + i * 58, 275, 46, "must ask “?” · must not quote “$”", size=9.5,
                  accent=True)
    o += text(345, 245, "Each case can fail. A sentence cannot.", 10.5, 700, ACCENT, anchor="start")
    o += text(345, 270, "Disagreements about the spec become disagreements about cases,", 9.5, 500,
              INK, anchor="start")
    o += text(345, 290, "which are quick to settle and stay settled.", 9.5, 500, INK, anchor="start")
    return o + "</svg>"


@fig("fig73-2")
def f73_2():
    W, H = 1000, 340
    o = head(W, H)
    _src("ch73-specs-evals")
    _src("ch72-problem")
    from spoke_spec.run import run
    from spoke_spec.spec import SPEC
    vs = ["v0", "v1", "v2"]
    res = {v: run(v) for v in vs}
    for j, v in enumerate(vs):
        tot = sum(x[0] for x in res[v].values())
        o += text(560 + j * 140, 24, f"{v}", 11, 700, INK)
        o += text(560 + j * 140, 42, f"{tot}/21 cases", 9, 600, ACCENT if tot == 21 else MUTED)
    for i, r in enumerate(SPEC):
        y = 56 + i * 38
        o += text(20, y + 16, f"{r.id}  {r.says}", 10, 500, INK, anchor="start")
        for j, v in enumerate(vs):
            ok, n = res[v][r.id]
            o += node(500 + j * 140, y, 120, 30, f"{ok}/{n}", accent=ok == n, dashed=ok < n,
                      size=10)
    o += note(560 + 70, 330, "morning: v0 → midday: v1 → afternoon: v2", MUTED, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    steps = ["Problem", "Spec as evals", "UX", "Pricing", "Launch"]
    for i, s in enumerate(steps):
        x = 4 + i * 152
        o += node(x, 44, 130, 52, s, accent=True, size=11)
        if i < len(steps) - 1:
            o += path([(x + 130, 70), (x + 152, 70)], accent=True)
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
