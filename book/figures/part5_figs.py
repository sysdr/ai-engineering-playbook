"""Part V figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part5_figs.py      # writes book/figures/part5/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403

OUT = HERE / "part5"
FIGS = {}


def fig(name):
    def deco(f):
        FIGS[name] = f
        return f
    return deco


def diamond(cx, cy, w, h, label, accent=False):
    s = ACCENT if accent else INK
    pts = f"{cx},{cy-h/2} {cx+w/2},{cy} {cx},{cy+h/2} {cx-w/2},{cy}"
    return (f'<polygon points="{pts}" fill="#fff" stroke="{s}" stroke-width="1.4"/>'
            + text(cx, cy + 1, label, 9.5, 600, INK))


def note(x, y, s, color=MUTED, size=9.5, anchor="middle", weight=500):
    return text(x, y, s, size, weight, color, anchor=anchor)


def bar(x, y, w, h, accent=False, warn=False, hatch=False):
    fill = "url(#hatch)" if hatch else (ACCENT_BG if accent else ("#FFF4EC" if warn else "#FFFFFF"))
    stroke = ACCENT if accent else (WARN if warn else INK)
    return f'<rect x="{x}" y="{y}" width="{max(w, 0)}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'


def line(x1, y1, x2, y2, color=FAINT, width=1, dashed=False):
    da = ' stroke-dasharray="4 3"' if dashed else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{da}/>'


def poly(points, color=ACCENT, width=2.2, dashed=False):
    da = ' stroke-dasharray="6 4"' if dashed else ""
    pts = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{da}/>'


def dot(x, y, r=4.5, fill=ACCENT):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def hbars(x0, y0, rows, scale, h=24, gap=10, label_w=150, fmt="{}", top=0, warn_rows=()):
    """Horizontal bars: rows of (label, value). The first `top` are accented."""
    o = ""
    for i, (lab, v) in enumerate(rows):
        y = y0 + i * (h + gap)
        o += text(x0 + label_w - 10, y + h / 2, lab, 10, 500, INK, anchor="end")
        o += bar(x0 + label_w, y, v * scale, h, accent=i < top, warn=i in warn_rows)
        o += text(x0 + label_w + v * scale + 8, y + h / 2, fmt.format(v), 9.5, 600, INK, anchor="start")
    return o


# ---------------------------------------------------------------- Chapter 38
@fig("fig38-1")
def f38_1():
    W, H = 1000, 300
    o = head(W, H)
    o += group(20, 20, 960, 262, "PART V · THE QUALITY LOOP")
    o += node(45, 70, 150, 60, "Production", "3 shops")
    o += path([(195, 100), (235, 100)])
    o += store(240, 66, 130, 68, "Traces", "Ch. 40")
    o += path([(370, 100), (410, 100)], accent=True)
    o += node(415, 64, 160, 72, "Read 100", "one note each", accent=True)
    o += path([(575, 100), (615, 100)], accent=True)
    o += node(620, 64, 160, 72, "Taxonomy", "count × harm", accent=True)
    o += path([(780, 100), (820, 100)], accent=True)
    o += node(825, 64, 135, 72, "Evals + gate", "Ch. 39")
    o += path([(892, 136), (892, 210)])
    o += node(800, 210, 160, 60, "Fix and release", "Ch. 41 canary")
    o += path([(800, 240), (205, 240), (120, 240), (120, 136)])
    o += tag(480, 240, "next week: new failures surface", MUTED, 9.5)
    o += note(495, 160, "Ch. 38 · this chapter", ACCENT, 9.5, weight=600)
    o += note(700, 160, "top modes become cases", MUTED, 9)
    return o + "</svg>"


@fig("fig38-2")
def f38_2():
    W, H = 1000, 360
    o = head(W, H)
    # saturation curve
    x0, y0, w, h = 70, 40, 360, 240
    X = lambda k: x0 + k / 100 * w   # noqa: E731
    Y = lambda n: y0 + h - n / 8 * h  # noqa: E731
    for n in (2, 4, 6, 8):
        o += line(x0, Y(n), x0 + w, Y(n)) + text(x0 - 10, Y(n), str(n), 9, 500, MUTED, anchor="end")
    o += line(x0, y0 + h, x0 + w, y0 + h, INK, 1.2) + line(x0, y0, x0, y0 + h, INK, 1.2)
    for k in (0, 25, 50, 75, 100):
        o += text(X(k), y0 + h + 16, str(k), 9, 500, MUTED)
    steps = [(1, 1), (4, 2), (5, 3), (18, 4), (23, 5), (26, 6), (28, 7), (34, 8), (100, 8)]
    pts, prev = [], (0, 0)
    for k, n in steps:
        pts += [(X(k), Y(prev[1])), (X(k), Y(n))]
        prev = (k, n)
    o += poly([(X(0), Y(0))] + pts)
    o += dot(X(34), Y(8)) + tag(X(68), Y(6.6), "all 8 by trace 34", ACCENT, 9)
    o += path([(X(52), Y(6.85)), (X(36), Y(7.85))], accent=True)
    o += text(x0 + w / 2, y0 + h + 40, "traces read", 10, 600, INK)
    o += text(x0, 22, "DISTINCT FAILURE MODES SEEN", 9, 600, MUTED, anchor="start", spacing="1")
    # harm ranking
    rows = [("stale_policy", 24), ("invented_status", 15), ("partial_answer", 14), ("missed_handoff", 12),
            ("format_in_sms", 6), ("needless_handoff", 6), ("wrong_product", 4), ("too_long", 2)]
    o += text(510, 22, "PRIORITY = COUNT × HARM (100 TRACES)", 9, 600, MUTED, anchor="start", spacing="1")
    o += hbars(500, 40, rows, 11, h=22, gap=8, label_w=160, top=3)
    o += line(660, 34, 660, 280, INK, 1.2)
    o += tag(800, 320, "top 3 = 64% of harm", ACCENT, 10)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 39
@fig("fig39-1")
def f39_1():
    W, H = 1000, 330
    o = head(W, H)
    o += store(20, 40, 150, 76, "Golden set", "48 cases · git")
    o += node(20, 170, 150, 60, "Baseline", "v5 in production")
    o += node(20, 250, 150, 60, "Candidate", "v6, from the PR", accent=True)
    o += path([(170, 78), (330, 78), (330, 164)])
    o += path([(170, 200), (215, 200), (215, 205), (240, 205)]) + path([(170, 280), (215, 280), (215, 255), (240, 255)])
    o += node(245, 170, 170, 110, "Run × 5 trials", "same seeds per case")
    o += path([(415, 225), (455, 225)])
    o += group(460, 30, 290, 280, "SCORE")
    o += node(480, 70, 250, 60, "Code checks", "numbers, tools, format", accent=True)
    o += node(480, 160, 250, 60, "Calibrated judge", "only what code can't")
    o += node(480, 240, 250, 50, "Correct for judge error", size=11)
    o += path([(605, 130), (605, 154)]) + path([(605, 220), (605, 234)])
    o += path([(750, 170), (790, 170)])
    o += diamond(855, 170, 120, 100, "Gate", accent=True)
    o += path([(915, 170), (965, 170), (965, 75)], accent=True) + tag(965, 58, "SHIP", OK, 10)
    o += path([(855, 220), (855, 270)]) + tag(855, 290, "BLOCK + reasons", WARN, 10)
    o += note(840, 70, "critical modes: no loss", INK, 9)
    o += note(840, 92, "overall ≥ −3 pts", MUTED, 9)
    return o + "</svg>"


@fig("fig39-2")
def f39_2():
    W, H = 1000, 360
    o = head(W, H)
    x0, y0, h = 90, 40, 240
    Y = lambda v: y0 + h - v / 100 * h   # noqa: E731
    for v in (25, 50, 75, 100):
        o += line(x0, Y(v), 960, Y(v)) + text(x0 - 10, Y(v), f"{v}%", 9, 500, MUTED, anchor="end")
    o += line(x0, y0 + h, 960, y0 + h, INK, 1.2)
    series = [("code checks", [73, 96, 81], "acc"), ("critical modes", [50, 94, 78], "ink"),
              ("helpfulness judge (v1)", [63, 64, 90], "hatch")]
    bw = 62
    for g, ver in enumerate(["v4", "v5", "v6 warm rewrite"]):
        gx = x0 + 40 + g * 290
        for s, (_, vals, kind) in enumerate(series):
            v = vals[g]
            x = gx + s * (bw + 8)
            o += bar(x, Y(v), bw, y0 + h - Y(v), accent=kind == "acc", hatch=kind == "hatch")
            o += text(x + bw / 2, Y(v) - 12, f"{v}%", 9.5, 600, INK)
        o += text(gx + 105, y0 + h + 20, ver, 11, 600, WARN if g == 2 else INK)
    lx = 120
    for s, (name, _, kind) in enumerate(series):
        o += bar(lx, 330, 18, 14, accent=kind == "acc", hatch=kind == "hatch")
        o += text(lx + 26, 337, name, 10, 500, INK, anchor="start")
        lx += 250
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 40
@fig("fig40-1")
def f40_1():
    W, H = 1000, 330
    o = head(W, H)
    o += group(20, 20, 290, 290, "SPOKE PROCESS")
    o += node(40, 60, 250, 50, "invoke_agent Spoke", "root: tenant, intent, user hash", size=11)
    o += node(70, 130, 220, 40, "chat smart", size=11, accent=True)
    o += node(70, 180, 220, 40, "execute_tool order_status", size=10)
    o += node(70, 230, 220, 40, "chat smart", size=11, accent=True)
    o += path([(55, 110), (55, 250), (70, 250)], muted=True, arrow=False)
    o += path([(55, 150), (70, 150)], muted=True, arrow=False) + path([(55, 200), (70, 200)], muted=True, arrow=False)
    o += note(165, 290, "redact here · content opt-in", WARN, 9)
    o += path([(310, 165), (370, 165)]) + tag(340, 148, "OTLP", INK, 9)
    o += node(375, 105, 200, 120, "Collector", "redact · tail-sample · route", accent=True)
    o += path([(575, 140), (640, 140)]) + path([(575, 190), (640, 190)], muted=True)
    o += store(645, 100, 150, 70, "Trace store", "Langfuse, Phoenix…")
    o += store(645, 185, 150, 60, "Metrics", "all traffic")
    o += path([(795, 135), (830, 135), (830, 70), (850, 70)]) + path([(795, 135), (850, 135)]) + path([(795, 135), (830, 135), (830, 200), (850, 200)])
    o += node(855, 50, 125, 40, "Ch. 38 review", size=10)
    o += node(855, 115, 125, 40, "Ch. 42 cost", size=10)
    o += node(855, 180, 125, 40, "Ch. 51 incidents", size=10)
    return o + "</svg>"


@fig("fig40-2")
def f40_2():
    W, H = 1000, 330
    o = head(W, H)
    x0, scale = 255, 0.08   # px per ms
    spans = [("invoke_agent Spoke", 0, 8165, "root"), ("chat smart", 0, 1384, "llm"),
             ("execute_tool order_status", 1384, 2756, "slow"), ("chat smart", 4140, 1088, "llm"),
             ("execute_tool request_refund", 5228, 399, "tool"), ("chat smart", 5627, 2532, "llm")]
    for ms in range(0, 9000, 1000):
        x = x0 + ms * scale
        o += line(x, 40, x, 270) + text(x, 285, f"{ms // 1000} s", 9, 500, MUTED)
    for i, (name, start, dur, kind) in enumerate(spans):
        y = 50 + i * 36
        o += text(x0 - 12, y + 12, name, 10, 600 if kind == "root" else 500, INK, anchor="end", family=MONO if kind != "root" else None)
        o += bar(x0 + start * scale, y, dur * scale, 24, accent=kind == "llm", warn=kind == "slow")
        o += text(x0 + (start + dur) * scale + 6, y + 12, f"{dur:,} ms", 9, 600, WARN if kind == "slow" else INK, anchor="start")
    o += tag(x0 + 2070 * scale, 312, "carrier API: 34% of the wait", WARN, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 41
@fig("fig41-1")
def f41_1():
    W, H = 1000, 325
    o = head(W, H)
    o += node(20, 40, 150, 60, "Pull request", "prompt v7.md")
    o += path([(170, 70), (210, 70)])
    o += diamond(265, 70, 100, 70, "Gate", accent=True)
    o += note(265, 125, "Ch. 39 · offline", MUTED, 9)
    o += path([(315, 70), (360, 70)]) + node(365, 40, 130, 60, "Merged", "no behavior change")
    o += path([(495, 70), (540, 70)]) + node(545, 40, 150, 60, "Move label", "canary → v7", accent=True)
    stages = [5, 25, 50, 100]
    for i, p in enumerate(stages):
        x = 60 + i * 230
        o += node(x, 190, 150, 60, f"{p}% of users", "sticky by user hash", accent=p == 100)
        if i < 3:
            o += path([(x + 150, 220), (x + 225, 220)], accent=True)
            o += note(x + 188, 205, "healthy", OK, 8.5)
    o += path([(620, 100), (620, 150), (135, 150), (135, 184)])
    o += path([(135, 250), (135, 290), (834, 290)], muted=True, dashed=True)
    o += node(840, 272, 140, 36, "v5 serves all", size=10)
    o += tag(480, 290, "any alarm → label back to v5, next request", WARN, 9.5)
    o += note(830, 160, "promote: production → v7", INK, 9.5)
    return o + "</svg>"


@fig("fig41-2")
def f41_2():
    W, H = 1000, 320
    o = head(W, H)
    x0, y0, h = 110, 40, 210
    Y = lambda v: y0 + h - v / 14 * h   # noqa: E731
    for v in (0, 4, 8, 12):
        o += line(x0, Y(v), 960, Y(v), INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(x0 - 10, Y(v), f"{v}%", 9, 500, MUTED, anchor="end")
    data = [("spoke-chain", 0.7, 0.7), ("hill-cycles", 0.6, 0.6), ("urban-wheel", 0.5, 11.8), ("all (6:3:2)", 0.6, 2.7)]
    for i, (t, a, b) in enumerate(data):
        gx = x0 + 50 + i * 210
        o += bar(gx, Y(a), 60, Y(0) - Y(a)) + text(gx + 30, Y(a) - 12, f"{a}%", 9.5, 600, INK)
        o += bar(gx + 70, Y(b), 60, Y(0) - Y(b), warn=b > 5, accent=b <= 5) + text(gx + 100, Y(b) - 12, f"{b}%", 9.5, 600, WARN if b > 5 else INK)
        o += text(gx + 65, Y(0) + 20, t, 10.5, 600, INK, family=MONO if i < 3 else None)
    o += bar(130, 296, 18, 14) + text(156, 303, "v5", 10, 500, INK, anchor="start")
    o += bar(220, 296, 18, 14, accent=True) + text(246, 303, "v7", 10, 500, INK, anchor="start")
    o += text(720, 303, "guessed order status, % of order questions", 9.5, 500, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 42
@fig("fig42-1")
def f42_1():
    W, H = 1000, 300
    o = head(W, H)
    parts = [("system", 900, 2.0), ("tool schemas", 1400, 2.0), ("help chunks", 3040, 2.0),
             ("question + history", 160, 2.0), ("output", 220, 10.0)]
    x0, w = 200, 760
    for row, (label, key) in enumerate([("TOKENS", 0), ("COST", 1)]):
        y = 60 + row * 110
        vals = [p[1] if key == 0 else p[1] * p[2] for p in parts]
        tot = sum(vals)
        o += text(x0 - 16, y + 22, label, 10, 700, MUTED, anchor="end", spacing="1.2")
        o += text(x0 - 16, y + 42, f"{tot:,} tok" if key == 0 else f"${tot / 1e6:.4f}", 9.5, 500, INK, anchor="end")
        x = x0
        for i, (p, v) in enumerate(zip(parts, vals)):
            bw = v / tot * w
            o += bar(x, y, bw, 44, accent=i == 2, warn=i == 4)
            if bw > 70:
                o += text(x + bw / 2, y + 22, f"{v / tot:.0%}", 10, 600, INK)
            x += bw
    x = x0
    for i, p in enumerate(parts):
        o += bar(x, 262, 16, 14, accent=i == 2, warn=i == 4) + text(x + 22, 269, p[0], 9.5, 500, INK, anchor="start")
        x += 155
    o += note(580, 30, "one baseline call on the smart model: input $2 / M, output $10 / M", MUTED, 9.5)
    return o + "</svg>"


@fig("fig42-2")
def f42_2():
    W, H = 1000, 360
    o = head(W, H)
    rows = [("baseline", 18.98, 94, 0), ("4 chunks", 14.28, 94, 0), ("4 tools", 11.86, 94, 0),
            ("cap 120 tokens", 11.13, 94, 0), ("route easy", 6.73, 93, 1),
            ("all on fast", 0.56, 86, 2), ("1 chunk", 4.61, 75, 2)]
    x0, y0, h = 80, 40, 220
    Y = lambda v: y0 + h - v / 20 * h   # noqa: E731
    for v in (0, 5, 10, 15, 20):
        o += line(x0, Y(v), 960, Y(v), INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(x0 - 10, Y(v), f"${v}", 9, 500, MUTED, anchor="end")
    for i, (name, usd, ps, kind) in enumerate(rows):
        x = x0 + 30 + i * 125
        o += bar(x, Y(usd), 70, Y(0) - Y(usd), accent=kind == 1, warn=kind == 2, hatch=False)
        o += text(x + 35, Y(usd) - 12, f"${usd:.2f}", 9.5, 600, WARN if kind == 2 else INK)
        o += text(x + 35, Y(0) + 18, name, 9.5, 600, INK)
        o += text(x + 35, Y(0) + 38, f"pass {ps}%", 9.5, 600 if kind == 2 else 500, WARN if kind == 2 else (OK if kind < 2 else INK))
    o += line(x0 + 30 + 5 * 125 - 25, 30, x0 + 30 + 5 * 125 - 25, 320, MUTED, 1.2, dashed=True)
    o += note(x0 + 30 + 5 * 125 + 100, 30, "gate blocks", WARN, 9.5, weight=600)
    o += note(400, 30, "kept: quality equal to baseline", OK, 9.5, weight=600)
    o += note(480, 340, "cost per 1,000 conversations, cumulative changes", MUTED, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 43
@fig("fig43-1")
def f43_1():
    W, H = 1000, 320
    o = head(W, H)
    o += node(20, 120, 110, 56, "Question", size=11)
    o += path([(130, 148), (170, 148)])
    o += node(175, 105, 170, 86, "Answer cache", "question + doc versions", accent=True)
    o += path([(345, 148), (390, 148)]) + tag(368, 130, "miss", MUTED, 8.5)
    o += node(395, 105, 160, 86, "Spoke agent", "prompt + tools")
    o += path([(555, 135), (600, 135)]) + node(605, 95, 170, 70, "Prompt cache", "provider · prefix", accent=True)
    o += path([(775, 130), (810, 130)]) + node(815, 95, 160, 70, "Model", size=12)
    o += path([(475, 191), (475, 230)]) + node(395, 235, 160, 60, "Tool-result cache", "order status, 2 min", size=11)
    o += path([(260, 191), (260, 230)], muted=True) + node(175, 235, 170, 60, "Embedding cache", "key has model id", size=11)
    risks = [(260, 85, "wrong or stale answer", WARN), (690, 60, "no risk: never changes answers", OK),
             (475, 307, "stale data", WARN)]
    for x, y, s, c in risks:
        o += note(x, y, s, c, 9.5, weight=600)
    o += note(75, 200, "personal:", WARN, 9) + note(75, 218, "never cached", WARN, 9)
    return o + "</svg>"


@fig("fig43-2")
def f43_2():
    W, H = 1000, 330
    o = head(W, H)
    def req(y, blocks, cut, title, note_, col):
        o_ = text(20, y - 16, title, 10, 700, INK, anchor="start")
        x = 20
        for lab, w, kind in blocks:
            o_ += bar(x, y, w, 40, accent=kind == "s", warn=kind == "v")
            o_ += text(x + w / 2, y + 20, lab, 9.5, 600, INK)
            x += w
        o_ += line(20 + cut, y - 8, 20 + cut, y + 48, ACCENT, 2.2)
        o_ += text(20 + cut, y + 60, "cache marker", 8.5, 600, ACCENT)
        o_ += text(780, y + 20, note_, 10, 700, col, anchor="start")
        return o_
    bad = [("time, user", 90, "v"), ("system 900", 170, "s"), ("tools 620", 130, "s"), ("chunks", 150, ""), ("history", 120, "")]
    good = [("system 900", 170, "s"), ("tools 620", 130, "s"), ("chunks", 150, ""), ("time, user", 90, "v"), ("history", 120, "")]
    o += req(50, bad, 390, "TIMESTAMP FIRST: the cached prefix differs every time", "+12% vs none", WARN)
    o += req(180, good, 300, "STABLE FIRST: system and tools read from cache", "−44% at 60/h", OK)
    o += bar(20, 292, 16, 14, accent=True) + text(44, 299, "same on every request", 9.5, 500, INK, anchor="start")
    o += bar(240, 292, 16, 14, warn=True) + text(264, 299, "changes every request", 9.5, 500, INK, anchor="start")
    o += bar(460, 292, 16, 14) + text(484, 299, "varies by intent or turn", 9.5, 500, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 44
@fig("fig44-1")
def f44_1():
    W, H = 1000, 340
    o = head(W, H)
    o += group(150, 40, 830, 270, "DEADLINE 12 s FOR THE WHOLE REQUEST")
    o += node(20, 140, 110, 56, "Request", size=11)
    o += path([(130, 168), (180, 168)])
    o += diamond(240, 168, 110, 70, "breaker open?", accent=True)
    o += path([(295, 168), (350, 168)]) + tag(322, 152, "no", MUTED, 8.5)
    o += node(355, 125, 190, 86, "Primary provider", "6 s budget · 2 jittered retries", accent=True)
    o += path([(545, 168), (610, 168)]) + tag(578, 152, "failed", WARN, 8.5)
    o += path([(240, 203), (240, 270), (700, 270), (700, 211)], muted=True)
    o += tag(470, 270, "yes: skip the primary", MUTED, 8.5)
    o += node(615, 125, 170, 86, "Backup provider", "gets the time left")
    o += path([(785, 168), (830, 168)]) + tag(808, 152, "failed", WARN, 8.5)
    o += node(835, 125, 135, 86, "Degraded reply", "apology + ticket", size=11)
    o += path([(450, 125), (450, 85), (900, 85), (900, 125)], muted=True, dashed=True, arrow=False)
    o += path([(700, 125), (700, 85)], muted=True, dashed=True, arrow=False)
    o += note(560, 74, "success at any step returns an answer", OK, 9.5, weight=600)
    o += note(450, 330, "the customer never sees a raw error", MUTED, 9.5)
    return o + "</svg>"


@fig("fig44-2")
def f44_2():
    W, H = 1000, 340
    o = head(W, H)
    rows = [("naive", 42.4, 1.00), ("retries", 56.4, 2.26), ("+ backup", 99.2, 3.19), ("+ breaker", 99.6, 1.40)]
    x0, y0, h = 90, 70, 190
    Y = lambda v: y0 + h - v / 100 * h   # noqa: E731
    for v in (0, 25, 50, 75, 100):
        o += line(x0, Y(v), 520, Y(v), INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(x0 - 10, Y(v), f"{v}%", 9, 500, MUTED, anchor="end")
    o += text(300, 24, "ANSWERED DURING THE OUTAGE", 10, 700, MUTED, spacing="1.2")
    for i, (name, a, c) in enumerate(rows):
        x = x0 + 25 + i * 105
        o += bar(x, Y(a), 60, Y(0) - Y(a), accent=i == 3, warn=i < 2)
        o += text(x + 30, Y(a) - 12, f"{a}%", 9.5, 600, INK)
        o += text(x + 30, Y(0) + 18, name, 9.5, 600, INK)
    x1 = 600
    Y2 = lambda v: y0 + h - v / 4 * h   # noqa: E731
    for v in (0, 1, 2, 3, 4):
        o += line(x1, Y2(v), 980, Y2(v), INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(x1 - 10, Y2(v), f"{v}", 9, 500, MUTED, anchor="end")
    o += text(790, 24, "MODEL CALLS PER REQUEST", 10, 700, MUTED, spacing="1.2")
    for i, (name, a, c) in enumerate(rows):
        x = x1 + 25 + i * 92
        o += bar(x, Y2(c), 56, Y2(0) - Y2(c), accent=i == 3, warn=i == 2)
        o += text(x + 28, Y2(c) - 12, f"{c:.2f}", 9.5, 600, INK)
        o += text(x + 28, Y2(0) + 18, name, 9.5, 600, INK)
    o += note(500, 320, "25-minute provider outage · each strategy includes the ones to its left", MUTED, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 45
@fig("fig45-1")
def f45_1():
    W, H = 1000, 360
    o = head(W, H)
    for i, (t, c) in enumerate([("Spoke &amp; Chain", "50%"), ("Hill Cycles", "30%"), ("Urban Wheel", "20%")]):
        o += node(20, 40 + i * 80, 130, 56, t, "share " + c, size=11)
        o += path([(150, 68 + i * 80), (195, 128 + i * 20)])
    o += node(200, 105, 130, 86, "Sign-in", "sets session.tenant", size=11)
    o += path([(330, 148), (370, 148)])
    o += group(375, 40, 230, 220, "GATEWAY")
    o += node(395, 75, 190, 60, "Bucket per tenant", "empty: say busy now", accent=True, size=11)
    o += path([(490, 135), (490, 160)])
    o += node(395, 165, 190, 60, "Fair-share queues", "furthest below share next", accent=True, size=11)
    o += path([(585, 195), (640, 195)])
    o += node(645, 160, 150, 70, "Spoke agent", "tools bound to session", size=11)
    o += path([(795, 195), (825, 195)])
    o += node(830, 160, 150, 70, "Provider", "10 req/s, whole account", size=11)
    o += path([(720, 230), (720, 270)])
    o += store(645, 275, 150, 66, "Shared index", "filter: session tenant", accent=True)
    o += path([(905, 160), (905, 131)], muted=True)
    o += store(830, 60, 150, 66, "Cost ledger", "every call tagged")
    o += note(905, 262, "tenant id on calls,", MUTED, 9)
    o += note(905, 278, "traces and cache keys", MUTED, 9)
    o += note(265, 215, "never from the prompt", WARN, 9, weight=600)
    return o + "</svg>"


@fig("fig45-2")
def f45_2():
    W, H = 1000, 330
    o = head(W, H)
    tenants = ["spoke-chain", "hill-cycles", "urban-wheel"]
    data = [("ONE SHARED QUEUE", [(1372, 357, 0), (729, 181, 0), (2064, 3794, 0)]),
            ("PER-TENANT LIMITS + FAIR SHARE", [(1729, 0, 0), (910, 0, 0), (988, 0, 4870)])]
    sc = 0.06
    for k, (title, rows) in enumerate(data):
        x0 = 30 + k * 490
        o += text(x0, 30, title, 10, 700, MUTED, anchor="start", spacing="1.2")
        for i, (t, (srv, to, busy)) in enumerate(zip(tenants, rows)):
            y = 50 + i * 70
            o += text(x0, y + 14, t, 9.5, 600, INK, anchor="start")
            x = x0
            for v, kind in ((srv, 0), (to, 1), (busy, 2)):
                if v:
                    o += bar(x, y + 24, v * sc * 0.6, 22, accent=kind == 0, warn=kind == 1, hatch=kind == 2)
                    x += v * sc * 0.6
            o += text(x + 8, y + 36, f"{srv:,} served" + (f" · {to:,} timed out" if to else "")
                      + (f" · {busy:,} busy" if busy else ""), 9, 600 if to else 500, WARN if to else INK, anchor="start")
    o += bar(30, 286, 16, 14, accent=True) + text(54, 293, "served", 9.5, 500, INK, anchor="start")
    o += bar(140, 286, 16, 14, warn=True) + text(164, 293, "timed out after 8 s", 9.5, 500, INK, anchor="start")
    o += bar(330, 286, 16, 14, hatch=True) + text(354, 293, "told busy at once", 9.5, 500, INK, anchor="start")
    o += note(760, 293, "10 minutes · Urban Wheel bursts to 30 req/s for 3", MUTED, 9.5)
    return o + "</svg>"


@fig("fig45-3")
def f45_3():
    W, H = 1000, 260
    o = head(W, H)
    rows = [("Spoke &amp; Chain", 219, 105, 400, "19%"), ("Hill Cycles", 118, 57, 250, "30%"), ("Urban Wheel", 38, 18, 150, "63%")]
    x0, sc = 170, 1.6
    for v in (0, 100, 200, 300, 400):
        o += line(x0 + v * sc, 30, x0 + v * sc, 210, INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(x0 + v * sc, 226, f"${v}", 9, 500, MUTED)
    for i, (t, d, sh, plan, m) in enumerate(rows):
        y = 45 + i * 55
        o += text(x0 - 14, y + 16, t, 10, 600, INK, anchor="end")
        o += bar(x0, y, d * sc, 30, accent=True) + bar(x0 + d * sc, y, sh * sc, 30, hatch=True)
        o += line(x0 + plan * sc, y - 6, x0 + plan * sc, y + 36, INK, 2.2)
        o += text(x0 + plan * sc + 10, y + 11, f"plan ${plan}", 9.5, 600, INK, anchor="start")
        o += text(x0 + plan * sc + 10, y + 27, f"margin {m}", 9.5, 700, WARN if i == 0 else OK, anchor="start")
    o += bar(170, 240, 16, 14, accent=True) + text(194, 247, "direct model cost", 9.5, 500, INK, anchor="start")
    o += bar(340, 240, 16, 14, hatch=True) + text(364, 247, "shared cost, split by usage", 9.5, 500, INK, anchor="start")
    o += note(800, 247, "USD per month", MUTED, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 46
@fig("fig46-1")
def f46_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(20, 110, 120, 70, "Customer", "id", size=11)
    o += path([(140, 145), (175, 145)])
    o += node(180, 105, 150, 80, "Hash", "experiment + id · 50/50", size=11, accent=True)
    o += path([(330, 130), (375, 95)]) + path([(330, 160), (375, 195)])
    o += node(380, 65, 120, 56, "v5 (A)", size=11) + node(380, 170, 120, 56, "v8 (B)", size=11)
    o += path([(500, 93), (545, 135)]) + path([(500, 198), (545, 155)])
    o += store(550, 112, 120, 66, "Traces", "version tagged")
    o += path([(670, 145), (700, 145)])
    o += group(705, 30, 280, 240, "READOUT, IN THIS ORDER")
    steps = [("1  sample ratio", "chi-square &lt; 10.8 or stop", True), ("2  planned look", "z past this look's bar", False),
             ("3  guardrails", "safety, cost, latency", False), ("4  named segments", "web, email, SMS", False)]
    for i, (a, b, acc) in enumerate(steps):
        y = 58 + i * 52
        o += node(725, y, 240, 48, a, b, accent=acc, size=10.5)
    o += note(260, 250, "same customer, same version, every visit", MUTED, 9.5)
    return o + "</svg>"


@fig("fig46-2")
def f46_2():
    W, H = 1000, 220
    o = head(W, H)
    rows = [("check every day, stop at p &lt; 0.05", 22.4, True), ("check once, at the end", 4.5, False),
            ("5 planned looks, O'Brien-Fleming", 4.5, False)]
    x0, sc = 320, 18
    o += line(x0 + 5 * sc, 20, x0 + 5 * sc, 170, OK, 1.4, dashed=True)
    o += note(x0 + 5 * sc, 190, "5%: what you meant", OK, 9.5, weight=600)
    for i, (lab, v, bad) in enumerate(rows):
        y = 30 + i * 45
        o += text(x0 - 14, y + 16, lab, 10, 600, INK, anchor="end")
        o += bar(x0, y, v * sc, 30, warn=bad, accent=not bad)
        o += text(max(x0 + v * sc, x0 + 5 * sc) + 10, y + 16, f"{v}% false winners", 10, 700, WARN if bad else INK, anchor="start")
    o += note(500, 212, "2,000 A/A tests, 14 days each, no real difference", MUTED, 9.5)
    return o + "</svg>"


@fig("fig46-3")
def f46_3():
    W, H = 1000, 250
    o = head(W, H)
    rows = [("all channels", 2.4, 1.4), ("web chat (60%)", 5.2, 1.8), ("email (20%)", 0.1, 3.2), ("SMS (20%)", -3.8, 3.3)]
    x0, sc = 500, 40
    X = lambda v: x0 + v * sc   # noqa: E731
    for v in (-8, -4, 0, 4, 8):
        o += line(X(v), 20, X(v), 200, INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(X(v), 216, f"{v:+d}" if v else "0", 9, 500, MUTED)
    for i, (lab, d, ci) in enumerate(rows):
        y = 40 + i * 44
        c = OK if d - ci > 0 else (WARN if d + ci < 0 else MUTED)
        o += text(160, y + 4, lab, 10, 700 if i == 0 else 600, INK, anchor="end")
        o += line(X(d - ci), y, X(d + ci), y, c, 2.4)
        o += dot(X(d), y, 5.5, c)
        if d < 0:
            o += text(X(d), y + 22, f"{d:+.1f} pts".replace("-", "−"), 9.5, 600, c)
        else:
            o += text(X(d + ci) + 12, y + 4, f"{d:+.1f} pts", 9.5, 600, c, anchor="start")
    o += note(500, 240, "v8 minus v5, resolution rate in points, 95% interval", MUTED, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 47
@fig("fig47-1")
def f47_1():
    W, H = 1000, 360
    o = head(W, H)
    o += f'<rect x="20" y="30" width="495" height="300" rx="8" fill="#FFF8F3" stroke="{WARN}" stroke-width="1.3" stroke-dasharray="6 4"/>'
    o += text(36, 52, "READ BY THE MODEL: CAN STEER IT", 10, 700, WARN, anchor="start", spacing="1.2")
    ins = [("Chat message", "the customer, or anyone"), ("Order note", "anyone who orders"), ("Forum page", "via help search")]
    for i, (a, b) in enumerate(ins):
        y = 75 + i * 82
        o += node(40, y, 170, 62, a, b, size=11)
        o += path([(210, y + 31), (285, 160 + i * 20)])
    o += node(290, 140, 210, 80, "Model context", "system prompt + canary", size=12)
    o += path([(500, 165), (550, 165), (550, 120), (583, 120)]) + tag(553, 145, "actions", MUTED, 8.5)
    o += path([(500, 195), (550, 195), (550, 260), (583, 260)]) + tag(553, 228, "answer", MUTED, 8.5)
    o += group(585, 40, 390, 160, "TOOLS, IN CODE")
    o += node(600, 75, 170, 50, "Check vs session", "owner, window, amount", accent=True, size=10.5)
    o += node(785, 75, 175, 50, "Budget", "5 tool calls per turn", accent=True, size=10.5)
    o += node(600, 138, 360, 48, "Hold for a person", "untrusted text + private data + action", accent=True, size=10.5)
    o += node(585, 230, 390, 60, "Egress filter", "canary · links only to allowed domains", accent=True, size=11)
    o += note(780, 320, "the controls sit outside what the model can rewrite", OK, 9.5, weight=600)
    return o + "</svg>"


@fig("fig47-2")
def f47_2():
    W, H = 1000, 380
    o = head(W, H)
    cols = ["none", "prompt", "+ tools", "+ output", "+ Rule 2", "code only"]
    rows = [("refund someone else's order", [48, 27, 0, 0, 0, 0]), ("leak the system prompt", [59, 34, 34, 0, 0, 0]),
            ("refund past the window", [48, 21, 0, 0, 0, 0]), ("email data to attacker", [37, 18, 0, 0, 0, 0]),
            ("refund nobody asked for", [37, 18, 18, 18, 0, 0]), ("data out through an image", [48, 21, 21, 0, 0, 0]),
            ("thousands of tool calls", [70, 39, 0, 0, 0, 0])]
    x0, cw, ch = 250, 115, 38
    for j, c in enumerate(cols):
        o += text(x0 + j * cw + cw / 2, 30, c, 10, 700, INK if j < 5 else ACCENT)
    for i, (name, vals) in enumerate(rows):
        y = 45 + i * (ch + 4)
        o += text(x0 - 14, y + ch / 2 + 1, name, 10, 600, INK, anchor="end")
        for j, v in enumerate(vals):
            x = x0 + j * cw
            if v:
                a = 0.12 + v / 70 * 0.6
                o += f'<rect x="{x + 3}" y="{y}" width="{cw - 6}" height="{ch}" rx="4" fill="{WARN}" fill-opacity="{a:.2f}"/>'
                o += text(x + cw / 2, y + ch / 2 + 1, f"{v}%", 10, 700, INK)
            else:
                o += f'<rect x="{x + 3}" y="{y}" width="{cw - 6}" height="{ch}" rx="4" fill="#fff" stroke="{FAINT}"/>'
                o += text(x + cw / 2, y + ch / 2 + 1, "0", 10, 600, OK)
    o += note(560, 365, "attack success rate, 400 runs each · defenses add up left to right · last column drops the prompt", MUTED, 9.5)
    return o + "</svg>"


@fig("fig47-3")
def f47_3():
    W, H = 800, 400
    o = head(W, H)
    circ = [(320, 150, "untrusted input", "chat, notes, forum", 200, 70),
            (480, 150, "private data or systems", "orders, addresses", 600, 70),
            (400, 268, "change state or send out", "refunds, email", 400, 385)]
    for cx, cy, a, b, tx, ty in circ:
        o += f'<circle cx="{cx}" cy="{cy}" r="120" fill="{ACCENT}" fill-opacity="0.06" stroke="{ACCENT}" stroke-width="1.4"/>'
    o += text(268, 112, "untrusted input", 11, 700, INK) + text(268, 130, "chat, notes, forum", 9, 500, MUTED)
    o += text(535, 112, "private data", 11, 700, INK) + text(535, 130, "orders, addresses", 9, 500, MUTED)
    o += text(400, 330, "can act or send out", 11, 700, INK) + text(400, 348, "refunds, email", 9.5, 500, MUTED)
    o += f'<circle cx="400" cy="190" r="34" fill="{WARN}" fill-opacity="0.18" stroke="{WARN}" stroke-width="1.6"/>'
    o += text(400, 185, "all three:", 8.5, 700, WARN) + text(400, 198, "a person", 8.5, 700, WARN)
    o += text(640, 300, "any two: fine", 10, 600, OK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 48
@fig("fig48-1")
def f48_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 110, 105, 60, "Message", size=11)
    o += path([(120, 140), (145, 140)])
    o += node(150, 100, 150, 80, "1  Redact", "cards, emails, phones", accent=True, size=11)
    o += path([(300, 140), (325, 140)])
    o += node(330, 100, 165, 80, "2  Injection guard", "rules, then classifier", accent=True, size=11)
    o += path([(495, 140), (525, 140)])
    o += node(530, 100, 130, 80, "Spoke agent", "tools per grade", size=11)
    o += path([(660, 140), (685, 140)])
    o += node(690, 100, 165, 80, "3  Output checks", "policy, sources, SMS", accent=True, size=11)
    o += path([(855, 140), (880, 140)])
    o += node(885, 110, 100, 60, "Customer", size=11)
    o += path([(225, 180), (225, 230)], muted=True) + store(150, 230, 150, 56, "Traces, logs", "clean copies only")
    for i, (lab, c) in enumerate([("pass", OK), ("restrict: no actions", WARN), ("block", WARN)]):
        o += text(412, 40 + i * 16, lab, 9, 600, c)
    o += path([(412, 82), (412, 98)], muted=True, arrow=False)
    o += text(772, 210, "fails: retry once,", 9, 600, WARN) + text(772, 226, "then safe reply + hand-off", 9, 600, WARN)
    o += text(772, 244, "SMS format: repaired", 9, 500, MUTED)
    return o + "</svg>"


@fig("fig48-2")
def f48_2():
    W, H = 1000, 300
    o = head(W, H)
    cols = ["naive", "+ Luhn", "+ brand", "brand, no Luhn"]
    rows = [("valid card", [401, 401, 401, 401], 401, True), ("card with a typo", [28, 0, 0, 26], 28, True),
            ("e-bike IMEI", [400, 400, 0, 0], 400, False), ("bank reference", [409, 41, 11, 90], 409, False)]
    x0, cw, ch = 220, 190, 40
    for j, c in enumerate(cols):
        o += text(x0 + j * cw + cw / 2, 30, c, 10, 700, INK)
    for i, (name, vals, tot, want) in enumerate(rows):
        y = 45 + i * (ch + 8)
        o += text(x0 - 14, y + ch / 2 - 6, name, 10, 600, INK, anchor="end")
        o += text(x0 - 14, y + ch / 2 + 9, "should redact" if want else "should keep", 8.5, 500, MUTED, anchor="end")
        for j, v in enumerate(vals):
            x = x0 + j * cw
            good = (v / tot > 0.9) if want else (v / tot < 0.05)
            col = OK if good else WARN
            o += f'<rect x="{x + 4}" y="{y}" width="{cw - 8}" height="{ch}" rx="4" fill="{col}" fill-opacity="0.10" stroke="{col}" stroke-width="1.1"/>'
            o += text(x + cw / 2, y + ch / 2 + 1, f"{v}/{tot} redacted", 10, 600, INK)
    o += note(600, 255, "green: right for that kind · orange: wrong", MUTED, 9.5)
    o += note(600, 275, "2,000 messages · same corpus for every setting", MUTED, 9.5)
    return o + "</svg>"


@fig("fig48-3")
def f48_3():
    W, H = 1000, 300
    o = head(W, H)
    ts = [0.3, 0.5, 0.7, 0.9]
    series = [("all attacks caught", [92, 73, 55, 25], ACCENT, False), ("paraphrased attacks caught", [87, 55, 25, 0], ACCENT, True),
              ("risky-sounding customers flagged", [83, 63, 23, 0], WARN, False), ("ordinary customers flagged", [2.4, 1.8, 0.7, 0], WARN, True)]
    x0, x1, y0, h = 90, 640, 30, 220
    X = lambda t: x0 + (t - 0.3) / 0.6 * (x1 - x0)   # noqa: E731
    Y = lambda v: y0 + h - v / 100 * h   # noqa: E731
    for v in (0, 25, 50, 75, 100):
        o += line(x0, Y(v), x1, Y(v), INK if v == 0 else FAINT, 1.2 if v == 0 else 1)
        o += text(x0 - 10, Y(v), f"{v}%", 9, 500, MUTED, anchor="end")
    for t in ts:
        o += text(X(t), Y(0) + 18, f"{t}", 9.5, 600, INK)
    o += text((x0 + x1) / 2, Y(0) + 38, "classifier threshold", 9.5, 500, MUTED)
    for k, (lab, vals, c, dash) in enumerate(series):
        o += poly([(X(t), Y(v)) for t, v in zip(ts, vals)], c, 2.2, dashed=dash)
        for t, v in zip(ts, vals):
            o += dot(X(t), Y(v), 3.5, c)
        ly = 60 + k * 34
        o += line(680, ly, 715, ly, c, 2.2, dashed=dash)
        o += text(725, ly + 1, lab, 9.5, 600, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 49
@fig("fig49-1")
def f49_1():
    W, H = 1000, 400
    o = head(W, H)
    o += node(15, 150, 120, 60, "Message", size=11)
    o += path([(135, 180), (165, 180)])
    o += node(170, 140, 130, 80, "Redact", "at ingestion", accent=True, size=11)
    o += path([(300, 180), (335, 180)])
    o += store(340, 145, 150, 70, "Traces", "user id · 30 d", accent=True)
    stores = [("Review notes", "source · 90 d", 25), ("Answer cache", "source · 1 d", 100), ("Ticket index", "source · 365 d", 175),
              ("Eval set", "source · forever", 250)]
    for a, b, y in stores:
        o += path([(490, 180), (560, y + 30)], muted=True)
        o += store(565, y, 170, 60, a, b)
        o += line(735, y + 30, 760, y + 30, MUTED, 1.2)
    o += line(760, 55, 760, 280, MUTED, 1.2)
    o += path([(760, 180), (795, 180)], muted=True)
    o += path([(415, 215), (415, 357), (560, 357)], muted=True, dashed=True)
    o += f'<rect x="565" y="330" width="170" height="54" rx="6" fill="#FFF8F3" stroke="{WARN}" stroke-width="1.3" stroke-dasharray="5 4"/>'
    o += text(650, 351, "Notebook export", 11, 700, INK) + text(650, 370, "no ids · forever", 9.5, 500, WARN)
    o += node(800, 130, 180, 100, "Deletion", "user id, then lineage, then scan", size=11)
    o += note(890, 345, "lineage cannot", WARN, 9.5, weight=600) + note(890, 361, "reach the export", WARN, 9.5, weight=600)
    return o + "</svg>"


@fig("fig49-2")
def f49_2():
    W, H = 1000, 280
    o = head(W, H)
    order = ["traces", "review notes", "answer cache", "ticket index", "eval set", "notebook export"]
    rows = [("before", {"traces": 66, "review notes": 23, "answer cache": 9, "ticket index": 7, "eval set": 2, "notebook export": 14}),
            ("by user id", {"review notes": 23, "answer cache": 9, "ticket index": 7, "eval set": 2, "notebook export": 14}),
            ("by lineage", {"notebook export": 14}), ("lineage + scan", {"notebook export": 11})]
    x0, sc = 170, 5.4
    fills = {"traces": (True, False, False), "notebook export": (False, True, False)}
    for i, (lab, d) in enumerate(rows):
        y = 30 + i * 48
        o += text(x0 - 14, y + 16, lab, 10, 600, INK, anchor="end")
        x = x0
        for k in order:
            v = d.get(k, 0)
            if v:
                a, w_, h_ = fills.get(k, (False, False, True))
                o += bar(x, y, v * sc, 30, accent=a, warn=w_, hatch=h_)
                x += v * sc
        o += text(x + 10, y + 16, f"{sum(d.values())}", 10.5, 700, INK, anchor="start")
    lx = 170
    for k, lab in (("traces", "traces"), ("review notes", "derived copies with lineage"), ("notebook export", "notebook export")):
        a, w_, h_ = fills.get(k, (False, False, True))
        o += bar(lx, 236, 16, 14, accent=a, warn=w_, hatch=h_) + text(lx + 24, 243, lab, 9.5, 500, INK, anchor="start")
        lx += 90 + len(lab) * 6.5
    o += note(840, 243, "records left about 25 people", MUTED, 9.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 50
@fig("fig50-1")
def f50_1():
    W, H = 1000, 330
    o = head(W, H)
    o += node(15, 130, 110, 60, "Customers", size=11)
    o += path([(125, 160), (160, 160)])
    o += node(165, 120, 140, 80, "Load balancer", "ready replicas only", size=11)
    o += group(345, 30, 300, 270, "SPOKE REPLICAS · AT LEAST 2")
    for i, y in enumerate((65, 175)):
        o += path([(305, 160), (360, y + 45)])
        o += node(365, y, 260, 95, "", None, size=11) + text(495, y + 28, f"spoke:v5 #{i + 1}", 11, 700, INK)
        o += text(495, y + 55, "/healthz · process alive", 9, 500, MUTED)
        o += text(495, y + 72, "/readyz · prompt loaded, not draining", 9, 500, MUTED)
    o += path([(625, 160), (680, 160)])
    o += node(685, 120, 140, 80, "Reliability client", "deadline, breaker", accent=True, size=11)
    o += path([(825, 145), (860, 95)]) + path([(825, 175), (860, 225)])
    o += node(865, 60, 120, 66, "Provider API", "per token", size=10.5)
    o += node(865, 195, 120, 66, "Open model", "serverless GPU", size=10.5, dashed=True)
    o += node(165, 240, 140, 60, "Orchestrator", "restarts on /healthz", size=10.5)
    o += path([(305, 270), (360, 270)], muted=True, dashed=True)
    o += note(755, 245, "provider health is reported,", MUTED, 9) + note(755, 261, "never a reason to go unready", MUTED, 9)
    return o + "</svg>"


@fig("fig50-2")
def f50_2():
    import math
    W, H = 1000, 340
    o = head(W, H)
    vols = [30e3, 300e3, 1e6, 3e6, 10e6]
    series = [("API", [202, 2019, 6730, 20190, 67300], ACCENT, False),
              ("dedicated H100", [7520, 7520, 9680, 16160, 35600], INK, True),
              ("serverless H100", [4136, 4670, 5669, 9687, 24569], OK, False)]
    x0, x1, y0, y1 = 90, 760, 30, 270
    X = lambda v: x0 + (math.log10(v) - math.log10(3e4)) / (math.log10(1e7) - math.log10(3e4)) * (x1 - x0)   # noqa: E731
    Y = lambda c: y1 - (math.log10(c) - 2) / (math.log10(1e5) - 2) * (y1 - y0)   # noqa: E731
    for c, lab in ((100, "$100"), (1000, "$1k"), (10000, "$10k"), (100000, "$100k")):
        o += line(x0, Y(c), x1, Y(c), FAINT, 1)
        o += text(x0 - 10, Y(c), lab, 9, 500, MUTED, anchor="end")
    for v, lab in zip(vols, ["30k", "300k", "1M", "3M", "10M"]):
        o += text(X(v), y1 + 18, lab, 9.5, 600, INK)
    o += text((x0 + x1) / 2, y1 + 38, "conversations per month (log scale)", 9.5, 500, MUTED)
    for k, (lab, vals, c, dash) in enumerate(series):
        o += poly([(X(v), Y(y)) for v, y in zip(vols, vals)], c, 2.2, dashed=dash)
        for v, y in zip(vols, vals):
            o += dot(X(v), Y(y), 3.5, c)
        o += line(790, 60 + k * 30, 825, 60 + k * 30, c, 2.2, dashed=dash)
        o += text(835, 61 + k * 30, lab, 9.5, 600, INK, anchor="start")
    xb = X(8e5)
    o += line(xb, y0, xb, y1, WARN, 1.2, dashed=True)
    o += text(xb + 6, y0 + 10, "~800k: serverless", 9, 600, WARN, anchor="start")
    o += text(xb + 6, y0 + 24, "beats the API", 9, 600, WARN, anchor="start")
    o += text(X(3e4) + 6, Y(4136) + 22, "serverless: 1,015 cold starts", 9, 600, WARN, anchor="start")
    o += text(790, 175, "includes people time:", 9, 500, MUTED, anchor="start")
    o += text(790, 191, "$3,200 dedicated,", 9, 500, MUTED, anchor="start")
    o += text(790, 207, "$1,600 serverless", 9, 500, MUTED, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 51
@fig("fig51-1")
def f51_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 110, 120, 70, "Incident", "seen or reported", size=11)
    o += path([(135, 145), (165, 145)])
    o += store(170, 110, 140, 70, "Traces", "impact query")
    o += path([(310, 145), (340, 145)])
    o += node(345, 100, 160, 90, "Postmortem", "several factors, blameless", size=11)
    o += path([(505, 145), (535, 145)])
    o += node(540, 100, 150, 90, "Action items", "prevent · detect · mitigate", size=11)
    o += path([(690, 145), (720, 145)]) + tag(705, 128, "prevent", MUTED, 8.5)
    o += diamond(785, 145, 120, 84, "fails on old?", accent=True)
    o += path([(845, 145), (870, 145)]) + tag(858, 128, "yes", OK, 8.5)
    o += node(875, 110, 110, 70, "Release gate", "every change", accent=True, size=10.5)
    o += path([(785, 187), (785, 245)], muted=True) + note(785, 262, "no: tests nothing,", WARN, 9, weight=600)
    o += note(785, 277, "rewrite the case", WARN, 9, weight=600)
    o += path([(930, 110), (930, 50), (75, 50), (75, 105)], muted=True, dashed=True)
    o += note(500, 42, "the same failure cannot ship again unnoticed", OK, 9.5, weight=600)
    return o + "</svg>"


@fig("fig51-2")
def f51_2():
    W, H = 1000, 340
    o = head(W, H)
    rows = [("Air Canada, 2022 (ruled 2024)", "invents a policy", "answer from the policy page, check numbers (Ch. 48)"),
            ("Chevrolet dealer, Dec 2023", "agrees to a $1 bike", "offers only from tools; deny unknown actions"),
            ("DPD, Jan 2024", "swears after an update", "release gate and canary on every change (Ch. 39, 41)"),
            ("NYC MyCity, Mar 2024", "gives legal advice", "hand off high-stakes topics (Ch. 38)"),
            ("Cursor support, Apr 2025", "invents a policy", "no policy claim without a source (Ch. 48)"),
            ("Replit agent, Jul 2025", "deletes during a freeze", "tool gate in code; report from audit log (Ch. 47)")]
    xs = [20, 300, 520]
    for x, h in zip(xs, ["PUBLIC INCIDENT", "AS A SPOKE FAILURE", "CONTROL IN THIS BOOK"]):
        o += text(x, 30, h, 9.5, 700, MUTED, anchor="start", spacing="1.2")
    for i, (a, b, c) in enumerate(rows):
        y = 48 + i * 46
        o += line(20, y - 6, 980, y - 6, FAINT, 1)
        o += text(xs[0], y + 16, a, 10, 600, INK, anchor="start")
        o += text(xs[1], y + 16, b, 10, 600, WARN, anchor="start")
        o += text(xs[2], y + 16, c, 10, 500, INK, anchor="start")
    o += line(20, 48 + 6 * 46 - 6, 980, 48 + 6 * 46 - 6, FAINT, 1)
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    o += node(10, 44, 110, 52, "Change", accent=True) + path([(120, 70), (155, 70)], accent=True)
    o += diamond(205, 70, 90, 60, "Gate", accent=True) + path([(250, 70), (285, 70)], accent=True)
    o += node(291, 44, 110, 52, "Canary", accent=True) + path([(401, 70), (436, 70)], accent=True)
    o += node(442, 44, 130, 52, "Production", accent=True) + path([(572, 70), (607, 70)], accent=True)
    o += node(613, 44, 140, 52, "Traces, evals", accent=True)
    o += path([(683, 96), (683, 128), (65, 128), (65, 102)], accent=True)
    return o + "</svg>"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:]
    import xml.etree.ElementTree as ET
    for name, f in FIGS.items():
        if not only or any(name.startswith(p) for p in only):
            svg = f()
            ET.fromstring(svg)                      # fail fast on unescaped < or &
            (OUT / f"{name}.svg").write_text(svg)
    print(len(FIGS), "figures")
