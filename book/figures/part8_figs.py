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


# ---------------------------------------------------------------- Chapter 74
@fig("fig74-1")
def f74_1():
    W, H = 1000, 330
    o = head(W, H)
    _src("ch74-ux")
    from spoke_ux.actions import DESIGNS, day
    x0, y0, w, h = 90, 30, 440, 240
    o += axes(x0, y0, w, h, "approval prompts in a day", "chance a prompt catches an error", yoff=50)
    for k in (0, 20, 40, 60, 80):
        o += text(x0 + k * w / 80, y0 + h + 16, str(k), 9, 500, MUTED)
    for v in (0, 0.5, 1.0):
        o += text(x0 - 10, y0 + h - v * h, f"{v:.0%}", 9, 500, MUTED, anchor="end")
    pts = [(x0 + i * w / 80, y0 + h - 0.95 * 0.5 ** (i / 30) * h) for i in range(81)]
    o += poly(pts, INK, 1.6)
    for n, lab in ((20, "risk-based: 20"), (80, "confirm all: 80")):
        x, y = x0 + n * w / 80, y0 + h - 0.95 * 0.5 ** (n / 30) * h
        o += dot(x, y, 5, ACCENT if n == 20 else INK)
        dy = -10 if n == 20 else 22
        o += note(x + 8 if n == 20 else x, y + dy, lab, ACCENT if n == 20 else INK, 9.5,
                  anchor="start" if n == 20 else "end")
    o += text(580, 40, "COST OF WRONG ACTIONS A DAY", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [(d, round(day(d)["cost"])) for d in DESIGNS]
    o += hbars(570, 60, rows, 2.2, h=30, gap=14, label_w=100, fmt="${}", top=0, warn_rows=())
    o += note(580, 230, "risk-based asks 20 times, with undo for bookings;", INK, 9.5, anchor="start")
    o += note(580, 250, "confirm-all asks 80 times and staff stop reading.", INK, 9.5, anchor="start")
    return o + "</svg>"


@fig("fig74-2")
def f74_2():
    W, H = 1000, 400
    o = head(W, H)
    o += (f'<rect x="15" y="15" width="600" height="370" rx="10" fill="#FFFFFF" stroke="{INK}" '
          f'stroke-width="1.4"/>')
    o += text(35, 40, "Inbox · Spoke for Shops", 10.5, 700, INK, anchor="start")
    o += node(35, 55, 560, 42, "Customer: “Disc brake rubs constantly.”", size=10)
    o += node(35, 105, 560, 92, "", accent=True, size=10)
    o += text(50, 124, "Draft: That sounds like a brakes job, usually $35–$60.", 10, 600, INK,
              anchor="start")
    o += text(50, 143, "Our next free slot is Thursday 10:00.", 10, 600, INK, anchor="start")
    o += node(45, 160, 170, 28, "why: “brake rubs” → brakes", size=8.5)
    o += node(225, 160, 160, 28, "source: price list", size=8.5)
    o += node(35, 210, 130, 34, "edit", size=10)
    o += node(175, 210, 130, 34, "send quote", accent=True, size=10)
    o += node(315, 210, 190, 34, "hand to a mechanic", size=10)
    o += node(35, 260, 560, 46, "✓ calendar checked  ·  ✓ parts in stock  ·  … holding slot", size=9.5)
    o += node(35, 318, 560, 46, "Booked Thursday 10:00 for Ana · undo (9:41 left)", dashed=True,
              size=9.5)
    labels = [(130, "preview: the draft is shown before anything is sent"),
              (174, "reasons and sources build calibrated trust"),
              (227, "edit and send: irreversible actions need a person"),
              (283, "progress: name each slow step as it happens"),
              (341, "undo: reversible actions run at once, with a window")]
    for y, t in labels:
        o += path([(600, y), (640, y)], muted=True)
        o += text(650, y, t, 9.5, 500, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 75
@fig("fig75-1")
def f75_1():
    import math
    W, H = 1000, 360
    o = head(W, H)
    _src("ch75-pricing")
    from spoke_pricing import pricing as pr
    x0, y0, w, h = 90, 25, 620, 270
    lx = lambda c: x0 + (math.log10(c) - math.log10(30)) / (math.log10(6000) - math.log10(30)) * w
    ly = lambda v: y0 + h - min(v, 400) / 400 * h
    o += axes(x0, y0, w, h, "conversations a month, per shop (log scale)", "dollars a month (top cut at $400)", yoff=62)
    for c in (50, 100, 500, 1000, 5000):
        o += text(lx(c), y0 + h + 16, f"{c:,}", 9, 500, MUTED)
    for v in (0, 100, 200, 300, 400):
        o += text(x0 - 8, ly(v), f"${v:,}", 9, 500, MUTED, anchor="end")
    cs = pr.SHOPS
    lines = [("cost to serve", lambda c: c * pr.COST_PER_CONV + pr.COST_PER_SHOP, INK, True),
             ("flat $99", pr.PLANS["flat $99"], MUTED, False),
             ("per resolved $0.40", pr.PLANS["per resolved $0.40"], ACCENT, False)]
    for name, f, col, dash in lines:
        o += poly([(lx(c), ly(f(c))) for c in cs if f(c) <= 420], col, 2.0 if col == ACCENT else 1.4,
                  dashed=dash)
    o += poly([(lx(c), ly(0.5 * c * pr.VALUE_PER_CONV)) for c in cs
               if 0.5 * c * pr.VALUE_PER_CONV <= 420], FAINT, 1.4, dashed=True)
    for c in cs:
        if pr.PLANS["per resolved $0.40"](c) <= 400:
            o += dot(lx(c), ly(pr.PLANS["per resolved $0.40"](c)), 2.8, ACCENT)
    o += group(745, 25, 240, 270, "READING IT")
    notes_ = [("per resolved $0.40", ACCENT), ("rises with value", INK), ("", INK),
              ("flat $99", MUTED), ("below cost for 4 big shops,", INK),
              ("above half the value for 7", INK), ("small ones", INK), ("", INK),
              ("dashed: cost to serve", INK), ("pale: half the value", INK)]
    for i, (t, col) in enumerate(notes_):
        o += text(765, 62 + i * 22, t, 9.5, 700 if col != INK else 500, col, anchor="start")
    return o + "</svg>"


@fig("fig75-2")
def f75_2():
    W, H = 1000, 330
    o = head(W, H)
    _src("ch75-pricing")
    from spoke_pricing.feedback import weeks
    on, off = weeks(), weeks(loop=False)
    x0, y0, w, h = 80, 25, 560, 240
    o += axes(x0, y0, w, h, "week of the pilot", "wrong outputs", yoff=48)
    sx = w / 12
    for k in (1, 4, 8, 12):
        o += text(x0 + (k - 0.5) * sx, y0 + h + 16, str(k), 9, 500, MUTED)
    for v in (0, 0.04, 0.08):
        o += text(x0 - 8, y0 + h - v / 0.1 * h, f"{v:.0%}", 9, 500, MUTED, anchor="end")
    step = lambda ys: [p for i, y in enumerate(ys) for p in ((x0 + i * sx, y0 + h - y / 0.1 * h),
                                                             (x0 + (i + 1) * sx, y0 + h - y / 0.1 * h))]
    o += poly(step(off), MUTED, 1.4, dashed=True)
    o += poly(step(on), ACCENT, 2.2)
    o += note(x0 + 12 * sx - 4, y0 + h - 0.08 / 0.1 * h - 8, "no loop", MUTED, 9, anchor="end")
    o += group(670, 25, 315, 285, "FIXED IN EACH RELEASE")
    rel = [("week 6", "misspelled part names"), ("week 8", "e-bike motor jobs, outdated prices"),
           ("week 10", "headset read as brakes"), ("still open", "tubeless, kids' sizes, cargo, non-English")]
    for i, (wk, t) in enumerate(rel):
        o += text(690, 64 + i * 40, wk, 9.5, 700, ACCENT if wk != "still open" else MUTED, anchor="start")
        o += text(690, 82 + i * 40, t, 9.5, 500, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 76
@fig("fig76-1")
def f76_1():
    W, H = 1000, 340
    o = head(W, H)
    _src("ch76-launch")
    from spoke_launch.rollout import WEEKS, decide
    x0, y0, w, h = 90, 30, 560, 200
    o += axes(x0, y0, w, h, "week of the rollout", "complaints per 1,000", yoff=50)
    sx = w / 5
    sy = lambda v: y0 + h - v / 3.0 * h
    o += line(x0, sy(2.0), x0 + w, sy(2.0), INK, 1.2, dashed=True)
    for v in (0, 1, 2, 3):
        o += text(x0 - 8, sy(v), str(v), 9, 500, MUTED, anchor="end")
    o += text(x0 - 62, 289, "SHOPS", 8.5, 700, MUTED, anchor="start", spacing="1")
    o += note(x0 + w - 4, sy(2.0) - 8, "guardrail 2.0", INK, 9, anchor="end")
    pts = []
    for i, wk in enumerate(WEEKS):
        cx = x0 + (i + 0.5) * sx
        d, _ = decide(wk)
        pts.append((cx, sy(wk["complaints_per_1k"])))
        o += text(cx, y0 + h + 16, str(wk["week"]), 9, 500, MUTED)
        o += node(cx - 45, 276, 90, 26, f"{wk['shops']:.0%}", size=9.5,
                  accent=d == "continue", dashed=d != "continue")
        o += text(cx, 318, d, 9, 700, ACCENT if d == "continue" else INK)
    o += poly(pts, ACCENT, 2.2)
    for x, y in pts:
        o += dot(x, y, 4.5, ACCENT)
    o += group(690, 30, 295, 230, "WEEK 2")
    for i, t in enumerate(["Complaints rose to 2.6 per 1,000", "as city shops joined: many",
                           "messages not in English.", "", "Paused at 20% of shops, added", "language cases to the spec,",
                           "shipped the fix, resumed."]):
        o += text(710, 70 + i * 25, t, 10, 500, INK, anchor="start")
    return o + "</svg>"


@fig("fig76-2")
def f76_2():
    W, H = 1000, 300
    o = head(W, H)
    o += text(20, 24, "A COMPETITOR CAN COPY IN A WEEK", 9, 600, MUTED, anchor="start", spacing="1")
    for i, t in enumerate(["the prompt", "the model choice", "the chat screen", "the price page"]):
        o += node(15 + i * 160, 40, 145, 46, t, dashed=True, size=9.5)
    o += text(20, 124, "TAKES A YEAR, AND GROWS WITH USE", 9, 600, ACCENT, anchor="start", spacing="1")
    moats = [("the spec", "cases from 40 shops (Ch. 73)"), ("the feedback loop", "edits become fixes (Ch. 75)"),
             ("integrations", "calendars, price lists, tills"), ("shop trust", "reasons, undo, handover (Ch. 74)"),
             ("distribution", "shops that already pay")]
    for i, (t, sub) in enumerate(moats):
        o += node(15 + i * 197, 140, 180, 64, t, sub, accent=True, size=10.5)
    o += text(500, 250, "Defend the product by investing where use makes it better, not where a", 10, 500,
              INK)
    o += text(500, 272, "new model makes everyone equal.", 10, 500, INK)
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
