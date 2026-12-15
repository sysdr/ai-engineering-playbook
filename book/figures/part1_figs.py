"""Part I figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part1_figs.py      # writes book/figures/part1/*.svg
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from part6_figs import bar, dot, hbars, line, note, poly  # noqa: E402

OUT = HERE / "part1"
FIGS = {}


def fig(name):
    def deco(f):
        FIGS[name] = f
        return f
    return deco


def axes(x0, y0, w, h, xlabel, ylabel, yoff=46):
    o = line(x0, y0 + h, x0 + w, y0 + h, INK, 1.2) + line(x0, y0, x0, y0 + h, INK, 1.2)
    o += note(x0 + w / 2, y0 + h + 34, xlabel, MUTED, 9)
    o += text(x0 - yoff, y0 + h / 2, ylabel, 9, 500, MUTED).replace(
        "<text ", f'<text transform="rotate(-90 {x0 - yoff} {y0 + h / 2})" ')
    return o


# ---------------------------------------------------------------- Chapter 1
@fig("fig01-1")
def f01_1():
    W, H = 1000, 400
    o = head(W, H)
    rings = [(20, 20, 960, 360, "ARTIFICIAL INTELLIGENCE", "rules, search, planning, and everything below"),
             (60, 75, 880, 290, "MACHINE LEARNING", "learns patterns from examples · Chapter 6"),
             (100, 130, 800, 220, "DEEP LEARNING", "many-layer neural networks · Chapter 7"),
             (140, 185, 720, 150, "LARGE LANGUAGE MODELS", "predict the next token, trained on text · Part II")]
    for i, (x, y, w, h, t, sub) in enumerate(rings):
        acc = i == 3
        o += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{ACCENT_BG if acc else "#FFFFFF"}" '
              f'stroke="{ACCENT if acc else INK}" stroke-width="{2.2 if acc else 1.2}"/>')
        o += text(x + 18, y + 20, t, 9.5, 700, ACCENT if acc else MUTED, anchor="start", spacing="1.2")
        o += text(x + w - 18, y + 20, sub, 9, 500, MUTED, anchor="end")
    ex = [("route a ticket by keyword rules", 205, 48), ("predict which members lapse", 150, 103),
          ("read handwritten tag digits", 150, 158)]
    for s, x, y in ex:
        o += tag(x + 260, y, f"Spoke: {s}", INK, 9)
    o += node(190, 225, 300, 90, "draft a reply to a customer", "generates text it was never shown", accent=True, size=11)
    o += node(510, 225, 320, 90, "answer from the help center", "only with retrieval · Part III", size=11)
    return o + "</svg>"


@fig("fig01-2")
def f01_2():
    W, H = 1000, 380
    o = head(W, H)
    o += node(15, 140, 140, 80, "4 shop tasks", "each with checks", size=11)
    o += path([(155, 180), (195, 180)])
    o += node(200, 140, 140, 80, "redact", "email, phone, card", accent=True, size=12)
    o += note(270, 240, "before anything leaves", ACCENT, 9, weight=600)
    for i, (name, score, warn) in enumerate([("confident", "7/8", True), ("careful", "8/8", False),
                                             ("terse", "3/8", True)]):
        y = 40 + i * 110
        o += path([(340, 180), (370, 180), (370, y + 35), (400, y + 35)])
        o += node(405, y, 150, 70, name, "assistant", size=12)
        o += path([(555, y + 35), (595, y + 35)])
        o += node(600, y, 150, 70, f"{score} checks", "rerun any time", size=12)
        if name == "confident":
            o += note(675, y + 86, "invented a $1,649 price", WARN, 9, weight=600)
    o += path([(750, 75), (785, 75), (785, 160), (820, 160)], muted=True)
    o += path([(750, 185), (820, 185)], muted=True)
    o += path([(750, 295), (785, 295), (785, 210), (820, 210)], muted=True)
    o += node(825, 130, 160, 110, "you decide", "would I send this?", size=12)
    o += note(905, 262, "the column only", MUTED, 9)
    o += note(905, 280, "a person can fill", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 2
@fig("fig02-1")
def f02_1():
    W, H = 1000, 380
    o = head(W, H)
    o += group(15, 20, 380, 340, "THE PROJECT ON DISK")
    files = [("pyproject.toml", "name, deps, scripts, ruff rules", True), ("uv.lock", "exact versions, committed", True),
             ("src/spoke_tool/", "settings · catalog · cli", False), ("tests/", "run on every push", False),
             (".github/workflows/test.yml", "the CI recipe", False)]
    for i, (f, sub, acc) in enumerate(files):
        y = 55 + i * 60
        o += text(40, y + 10, f, 10.5, 600, ACCENT if acc else INK, anchor="start", family=MONO)
        o += text(40, y + 32, sub, 9, 400, MUTED, anchor="start")
    o += group(420, 20, 565, 340, "EVERY PUSH, IN A CLEAN MACHINE")
    steps = [("checkout", "the commit"), ("uv sync --locked", "fails if the lock is stale"),
             ("ruff check", "lint"), ("ruff format --check", "style"), ("pytest", "behavior")]
    for i, (s, sub) in enumerate(steps):
        x = 440 + (i % 3) * 180
        y = 60 + (i // 3) * 130
        o += node(x, y, 160, 70, s, sub, accent=i == 1, size=11)
        if i in (0, 1, 3):
            o += path([(x + 160, y + 35), (x + 180, y + 35)])
    o += path([(880, 130), (880, 165), (520, 165), (520, 190)])
    o += node(800, 190, 160, 70, "green check", "merge allowed", size=11)
    o += path([(780, 225), (800, 225)])
    o += note(700, 320, "same versions on your laptop, a colleague's and CI: “works on my machine” goes away", MUTED, 9)
    return o + "</svg>"


@fig("fig02-2")
def f02_2():
    W, H = 1000, 300
    o = head(W, H)
    o += node(10, 110, 210, 80, "arguments", "spoke-tool price SKU", size=12)
    o += node(10, 210, 210, 60, "environment", "SPOKE_DB, SPOKE_MAX_RESULTS", size=10.5)
    o += path([(220, 150), (330, 150)])
    o += path([(220, 240), (270, 240), (270, 165), (330, 165)], muted=True)
    o += node(335, 100, 200, 110, "spoke-tool", "settings checked once at start", accent=True, size=13)
    o += path([(535, 120), (640, 120), (640, 60), (680, 60)])
    o += node(685, 30, 290, 60, "stdout: the data", "a table, or JSON with --json", size=11)
    o += path([(535, 155), (680, 155)])
    o += node(685, 125, 290, 60, "stderr: messages and logs", "never mixed into the data", size=11)
    o += path([(535, 190), (640, 190), (640, 250), (680, 250)], accent=True)
    o += node(685, 220, 290, 60, "exit code", "0 ok · 1 not found · 2 bad config", accent=True, size=11)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 3
@fig("fig03-1")
def f03_1():
    W, H = 1000, 420
    o = head(W, H)
    o += node(15, 60, 130, 70, "client", "POST /drafts", size=12)
    o += path([(145, 95), (195, 95)])
    o += node(200, 55, 160, 80, "accept or refuse", "room in the queue?", size=11)
    o += path([(280, 135), (280, 185)], muted=True)
    o += node(200, 190, 160, 60, "429 + Retry-After", "answered at once", size=10.5)
    o += path([(360, 95), (410, 95)], accent=True)
    o += tag(385, 78, "202", ACCENT, 9)
    o += group(415, 30, 195, 130, "QUEUE · 24 SLOTS")
    for i in range(7):
        o += bar(432 + i * 24, 70, 16, 60, accent=i < 4)
    o += path([(610, 95), (628, 95)], accent=True)
    o += group(630, 30, 350, 260, "8 WORKERS · EACH JOB")
    o += node(650, 60, 150, 60, "deadline", "0.5 s per call", size=11)
    o += node(815, 60, 150, 60, "retry", "3 tries, backoff + jitter", size=11)
    o += path([(800, 90), (815, 90)])
    o += path([(890, 120), (890, 150)])
    o += node(815, 150, 150, 60, "model", "slow, flaky, varied", size=11)
    o += path([(815, 180), (800, 180)])
    o += node(650, 150, 150, 60, "check properties", "order named · no refund", accent=True, size=10.5)
    o += path([(725, 210), (725, 240)])
    o += node(650, 240, 315, 40, "done · needs a human · failed, with a reason", size=9.5)
    o += node(15, 300, 300, 70, "GET /drafts/{id}", "poll until done", size=12)
    o += path([(315, 335), (640, 335), (640, 280)], muted=True, dashed=True)
    o += note(500, 400, "the HTTP request never waits for the model: slow calls cannot pile up behind the front door", MUTED, 9)
    return o + "</svg>"


@fig("fig03-2")
def f03_2():
    W, H = 1000, 300
    o = head(W, H)
    o += text(20, 22, "120 REQUESTS IN BURSTS · 10% OVERLOAD ERRORS · 3% HANGS OF 2 S", 9, 600, MUTED, anchor="start", spacing="1")
    groups = [("requests that failed", 14, 1, 20, "{}"), ("p95 latency, seconds", 2.0, 0.52, 2.2, "{:.2f}"),
              ("told “retry shortly”", 0, 26, 30, "{}")]
    for i, (lab, naive, safe, mx, fmt) in enumerate(groups):
        x = 30 + i * 330
        o += text(x, 60, lab, 10.5, 600, INK, anchor="start")
        for j, (who, v) in enumerate([("naive", naive), ("safe", safe)]):
            y = 85 + j * 50
            o += text(x + 60, y + 15, who, 10, 500, INK, anchor="end")
            o += bar(x + 70, y, v / mx * 220, 30, accent=who == "safe", warn=who == "naive" and i < 2)
            o += text(x + 78 + v / mx * 220, y + 15, fmt.format(v), 9.5, 600, INK, anchor="start")
    o += note(500, 230, "the safe service turns hangs and overloads into quick, honest answers:", INK, 9.5, weight=600)
    o += note(500, 252, "26 clients retry a moment later, instead of 14 customers getting an error after a long wait", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 4
@fig("fig04-1")
def f04_1():
    W, H = 1000, 380
    o = head(W, H)
    x0, y0 = 80, 330
    o += line(x0, y0, x0 + 360, y0, INK, 1.2) + line(x0, y0, x0, y0 - 290, INK, 1.2)
    o += note(x0 + 180, y0 + 30, "count of “chain”", MUTED, 9)
    o += text(x0 - 30, y0 - 145, "count of “drops”", 9, 500, MUTED).replace(
        "<text ", f'<text transform="rotate(-90 {x0 - 30} {y0 - 145})" ')
    vecs = [("query", 1, 0.6, ACCENT), ("chain-drops", 3, 2.0, INK), ("chain-wear", 3.2, 0.2, MUTED)]
    for name, a, b, c in vecs:
        x, y = x0 + a * 100, y0 - b * 100
        o += f'<line x1="{x0}" y1="{y0}" x2="{x}" y2="{y}" stroke="{c}" stroke-width="{2.4 if c == ACCENT else 1.6}" marker-end="url(#{"aa" if c == ACCENT else "a"})"/>'
        o += text(x + 8, y + (12 if name == "query" else -10), name, 10, 600, c, anchor="start")
    o += note(250, 30, "same direction = similar, whatever the length", INK, 9.5, weight=600)
    o += group(500, 30, 480, 320, "COSINE ON WORD COUNTS · REAL RUN")
    rows = [("“my chain keeps falling off”", "chain-drops", "0.417", True),
            ("“how do I cancel my order”", "cancel-order", "0.298", True),
            ("“brakes squeal when wet”", "squeaky-brakes", "0.255", True),
            ("“derailleur problem”", "nothing shares a word", "0.000", False)]
    for i, (q, top, s, ok) in enumerate(rows):
        y = 80 + i * 66
        o += text(520, y, q, 10, 600, INK, anchor="start")
        o += text(520, y + 22, f"top: {top}", 9.5, 500, MUTED if ok else WARN, anchor="start")
        o += text(960, y + 10, s, 10.5, 700, ACCENT if ok else WARN, anchor="end", family=MONO)
    o += note(740, 335, "no shared word, no match: Chapter 16's embeddings fix this", WARN, 9, weight=600)
    return o + "</svg>"


GD = {0.001: [13.438, 13.09, 12.754, 12.432, 12.123, 11.826, 11.541, 11.266, 11.003, 10.75, 10.506, 10.273,
              10.048, 9.832, 9.625, 9.426, 9.235, 9.051, 8.874, 8.705],
      0.01: [13.438, 10.485, 8.513, 7.196, 6.317, 5.731, 5.339, 5.077, 4.903, 4.786, 4.708, 4.656, 4.622, 4.599,
             4.583, 4.573, 4.566, 4.561, 4.558, 4.556],
      0.1: [13.438, 4.655] + [4.553] + [4.552] * 17,
      1.1: [13.438, 345.228]}


@fig("fig04-2")
def f04_2():
    W, H = 1000, 360
    o = head(W, H)
    x0, y0, w, h = 90, 30, 560, 260
    o += axes(x0, y0, w, h, "steps (one point every 10)", "mean squared error, millions")
    X = lambda i: x0 + i / 19 * w  # noqa: E731
    Y = lambda v: y0 + h - min(v, 16) / 16 * h  # noqa: E731
    for v in (0, 4, 8, 12, 16):
        o += line(x0, Y(v), x0 + w, Y(v), GRID) + text(x0 - 10, Y(v), str(v), 8.5, 500, MUTED, anchor="end")
    styles = {0.001: (MUTED, "0.001: still sliding after 2,000 steps"), 0.01: (INK, "0.01: there by step 188"),
              0.1: (ACCENT, "0.1: there by step 17"), 1.1: (WARN, "1.1: overshoots, then explodes")}
    for lr, hist in GD.items():
        c, lab = styles[lr]
        pts = [(X(i), Y(v)) for i, v in enumerate(hist)]
        o += poly(pts, c, 2.4 if lr == 0.1 else 1.6, dashed=lr == 1.1)
    for i, (lr, (c, lab)) in enumerate(styles.items()):
        o += line(690, 70 + i * 40, 720, 70 + i * 40, c, 2.4) + text(730, 70 + i * 40, lab, 9.5, 600, c, anchor="start")
    o += note(820, 250, "best possible: 4.55", INK, 9.5, weight=600)
    o += note(820, 272, "(the line explains 19% of spend)", MUTED, 9)
    return o + "</svg>"


@fig("fig04-3")
def f04_3():
    W, H = 1000, 280
    o = head(W, H)
    labels = ["refund", "returns", "order", "sizing"]
    temps = [(0.5, [0.85, 0.14, 0.00, 0.00], "0.63 bits"), (1.0, [0.67, 0.27, 0.05, 0.01], "1.17 bits"),
             (2.0, [0.49, 0.31, 0.13, 0.06], "1.66 bits")]
    o += text(20, 22, "SCORES 3.1, 2.2, 0.4, -1.0 THROUGH SOFTMAX AT THREE TEMPERATURES", 9, 600, MUTED, anchor="start", spacing="1")
    for k, (t, ps, ent) in enumerate(temps):
        x = 40 + k * 320
        o += text(x + 130, 55, f"T = {t}", 11, 700, ACCENT if t == 1.0 else INK)
        for i, (lab, p) in enumerate(zip(labels, ps)):
            bx = x + 10 + i * 62
            hh = p * 150
            o += bar(bx, 220 - hh, 44, hh, accent=i == 0)
            o += text(bx + 22, 232, lab, 8.5, 500, MUTED)
            o += text(bx + 22, 210 - hh, f"{p:.2f}", 8.5, 600, INK)
        o += note(x + 130, 260, f"entropy {ent}", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 5
@fig("fig05-1")
def f05_1():
    W, H = 1000, 360
    o = head(W, H)
    o += node(10, 130, 120, 80, "export", "944 rows", size=12)
    steps = [("dedupe", "−44 copies"), ("normalize", "case, $, dates"), ("validate", "rules per column")]
    x = 160
    for s_, sub in steps:
        o += path([(x - 30, 170), (x, 170)])
        o += node(x, 130, 125, 80, s_, sub, size=12)
        x += 150
    o += path([(585, 165), (605, 165), (605, 95), (630, 95)], accent=True)
    o += node(635, 55, 160, 80, "878 clean", "match the source exactly", accent=True, size=12)
    o += path([(585, 175), (605, 175), (605, 250), (630, 250)], muted=True)
    o += node(635, 210, 160, 80, "22 quarantined", "a person decides", size=12)
    o += note(715, 308, "16 prices 100x (cents?) · 6 closed before opened", WARN, 9)
    o += path([(795, 95), (835, 95)], accent=True)
    o += node(840, 55, 150, 80, "join customers", "26 walk-ins kept", size=11.5)
    o += note(500, 30, "fix what has one right answer; quarantine what needs judgment", INK, 9.5, weight=600)
    o += note(300, 250, "the US date 05/07/2026 and “ FLAT REPAIR ” each have one right answer", MUTED, 9)
    return o + "</svg>"


@fig("fig05-2")
def f05_2():
    W, H = 1000, 380
    o = head(W, H)
    import random
    rng = random.Random(3)
    custs = [rng.randrange(14) for _ in range(40)]
    for k, (title, mode) in enumerate([("RANDOM ROWS · 121 OF 141 TEST CUSTOMERS ALSO IN TRAIN", "rows"),
                                       ("WHOLE CUSTOMERS · 0 SHARED", "cust")]):
        x0 = 20 + k * 500
        o += text(x0, 25, title, 9, 600, WARN if k == 0 else ACCENT, anchor="start", spacing="1")
        o += text(x0, 55, "train", 10, 600, INK, anchor="start")
        o += text(x0, 225, "test", 10, 600, INK, anchor="start")
        tr = tst = 0
        for i, c in enumerate(custs):
            is_test = (rng.random() < 0.25) if mode == "rows" else (c % 4 == 0)
            col = ["#2563EB", "#0D9488", "#7C3AED", "#DC2626", "#EA580C", "#DB2777", "#334155"][c % 7]
            if is_test:
                xx, yy = x0 + 60 + (tst % 10) * 38, 212 + (tst // 10) * 34
                tst += 1
            else:
                xx, yy = x0 + 60 + (tr % 10) * 38, 40 + (tr // 10) * 34
                tr += 1
            o += f'<rect x="{xx}" y="{yy}" width="28" height="24" rx="3" fill="#fff" stroke="{col}" stroke-width="2"/>'
            o += text(xx + 14, yy + 12, chr(65 + c), 9, 700, col)
    o += note(500, 330, "letter = customer. A model that has seen customer B in training gets B's other tickets", INK, 9.5, weight=600)
    o += note(500, 352, "half right for free, and the test score stops predicting how it does on new customers", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 6
@fig("fig06-1")
def f06_1():
    W, H = 1000, 360
    o = head(W, H)
    o += text(20, 22, "LOGISTIC REGRESSION · 3,000 CUSTOMERS SIX MONTHS LATER · THRESHOLD 0.5", 9, 600, MUTED, anchor="start", spacing="1")
    x0, y0, c = 200, 70, 150
    o += text(x0 + c, y0 - 18, "predicted to lapse", 9.5, 600, INK) + text(x0 + c / 2 + 2 * c - c / 2 + c / 2, y0 - 18, "", 9)
    o += text(x0 + c / 2, y0 - 2, "no", 9, 500, MUTED) + text(x0 + 1.5 * c, y0 - 2, "yes", 9, 500, MUTED)
    o += text(x0 - 50, y0 + 63, "stayed", 10, 600, INK) + text(x0 - 50, y0 + 173, "lapsed", 10, 600, INK)
    cells = [(0, 0, "2,575", "correctly left alone", False), (1, 0, "30", "offer wasted", False),
             (0, 1, "284", "missed", True), (1, 1, "111", "caught", False)]
    for i, j, n, sub, warn in cells:
        x, y = x0 + i * c, y0 + j * (c - 40) + 8
        acc = (i, j) == (1, 1)
        o += (f'<rect x="{x}" y="{y}" width="{c}" height="{c - 40}" fill="{ACCENT_BG if acc else ("#FFF4EC" if warn else "#fff")}" '
              f'stroke="{ACCENT if acc else (WARN if warn else INK)}" stroke-width="1.4"/>')
        o += text(x + c / 2, y + 40, n, 14, 700, INK) + text(x + c / 2, y + 70, sub, 9, 500, MUTED)
    o += group(560, 50, 420, 270, "WHAT EACH NUMBER SAYS")
    rows = [("accuracy 0.895", "beats “nobody lapses” (0.868) by only 3 points"),
            ("precision 0.787", "of 141 flagged, 111 really lapsed"),
            ("recall 0.281", "of 395 who lapsed, it caught 111"),
            ("ROC AUC 0.805", "ranking quality at every threshold"),
            ("PR AUC 0.500", "the same for the rare class; baseline 0.132")]
    for i, (a, b) in enumerate(rows):
        y = 90 + i * 44
        o += text(580, y, a, 10.5, 700, ACCENT if i in (2, 4) else INK, anchor="start", family=MONO)
        o += text(580, y + 18, b, 9, 500, MUTED, anchor="start")
    return o + "</svg>"


ROWS6 = [(0.05, 2000, -10344), (0.1, 1089, -351), (0.15, 677, 2589), (0.2, 484, 3702), (0.25, 362, 4128),
         (0.3, 294, 3906), (0.35, 236, 4236), (0.4, 194, 4056), (0.45, 167, 3759), (0.5, 141, 3879),
         (0.55, 122, 3408), (0.6, 108, 3078), (0.65, 98, 3012), (0.7, 90, 2754), (0.75, 77, 2409),
         (0.8, 67, 2127), (0.85, 45, 1485), (0.9, 1, 39)]


@fig("fig06-2")
def f06_2():
    W, H = 1000, 340
    o = head(W, H)
    x0, y0, w, h = 110, 30, 590, 240
    o += axes(x0, y0, w, h, "threshold: send the offer to everyone above it", "net value, $", yoff=84)
    X = lambda t: x0 + (t - 0.05) / 0.85 * w  # noqa: E731
    Y = lambda v: y0 + h - (v + 11000) / 16000 * h  # noqa: E731
    for v in (-10000, -5000, 0, 5000):
        o += line(x0, Y(v), x0 + w, Y(v), GRID if v else FAINT, 1 if v else 1.4)
        o += text(x0 - 10, Y(v), f"{v:,}", 8.5, 500, MUTED, anchor="end")
    for t in (0.1, 0.3, 0.5, 0.7, 0.9):
        o += text(X(t), y0 + h + 14, f"{t:.1f}", 8.5, 500, MUTED)
    o += poly([(X(t), Y(v)) for t, _, v in ROWS6], ACCENT, 2.4)
    o += dot(X(0.35), Y(4236)) + note(X(0.35), Y(4236) - 18, "0.35: $4,236", ACCENT, 9.5, weight=700)
    o += dot(X(0.5), Y(3879), fill=INK) + note(X(0.5) + 50, Y(3879) + 20, "0.5: $3,879", INK, 9)
    o += dot(X(0.05), Y(-10344), fill=WARN) + note(X(0.05) + 70, Y(-10344), "0.05: −$10,344", WARN, 9, weight=600)
    o += group(730, 40, 255, 220, "THE MONEY")
    for i, s in enumerate(["offer costs $15", "a saved customer: $180", "offer saves 30% of leavers",
                           "a wide plateau from 0.2 to 0.5:", "the extremes are what hurt"]):
        o += note(857, 80 + i * 34, s, INK if i < 3 else ACCENT, 9.5, weight=600 if i >= 3 else 500)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 7
@fig("fig07-1")
def f07_1():
    W, H = 1000, 380
    o = head(W, H)
    o += group(15, 30, 150, 300, "INPUT")
    for r in range(8):
        for c in range(8):
            v = [0, 0, 5, 13, 9, 1, 0, 0, 0, 0, 13, 15, 10, 15, 5, 0, 0, 3, 15, 2, 0, 11, 8, 0, 0, 4, 12, 0, 0, 8, 8,
                 0, 0, 5, 8, 0, 0, 9, 8, 0, 0, 4, 11, 0, 1, 12, 7, 0, 0, 2, 14, 5, 10, 12, 0, 0, 0, 0, 6, 13, 10, 0, 0, 0][r * 8 + c]
            g = int(255 - v / 16 * 220)
            o += f'<rect x="{35 + c * 14}" y="{70 + r * 14}" width="13" height="13" fill="rgb({g},{g},{g})"/>'
    o += note(90, 200, "8 × 8 pixels", INK, 9.5, weight=600)
    o += note(90, 220, "= 64 numbers", MUTED, 9)
    o += note(90, 280, "a repair tag digit", MUTED, 9)

    def col(x, n, label, acc=False):
        out = ""
        ys = [70 + i * (220 / (n - 1)) for i in range(n)]
        for y in ys:
            out += f'<circle cx="{x}" cy="{y}" r="9" fill="{ACCENT_BG if acc else "#fff"}" stroke="{ACCENT if acc else INK}" stroke-width="1.4"/>'
        out += note(x, 315, label, INK, 9.5, weight=600)
        return out, ys
    a, ya = col(240, 8, "64 inputs")
    b, yb = col(430, 8, "64 hidden (ReLU)")
    c, yc = col(620, 10, "10 scores → softmax", acc=True)
    for y1 in ya:
        for y2 in yb:
            o += line(249, y1, 421, y2, FAINT, 0.6)
    for y1 in yb:
        for y2 in yc:
            o += line(439, y1, 611, y2, FAINT, 0.6)
    o += a + b + c
    for i, y in enumerate(yc):
        o += text(640, y, str(i), 9, 600, ACCENT if i == 0 else MUTED, anchor="start")
    o += note(335, 50, "W1: 64 × 64", MUTED, 9) + note(525, 50, "W2: 64 × 10", MUTED, 9)
    o += path([(240, 345), (620, 345)], accent=True)
    o += note(430, 362, "forward: pixels to probabilities", ACCENT, 9, weight=600)
    o += group(700, 30, 285, 300, "ONE TRAINING STEP")
    for i, (s, sub) in enumerate([("forward", "32 images at once"), ("loss", "how wrong, in one number"),
                                  ("backward", "chain rule: blame per weight"), ("update", "w ← w − 0.1 × gradient")]):
        y = 60 + i * 65
        o += node(725, y, 235, 50, s, sub, accent=i == 2, size=11)
        if i < 3:
            o += path([(842, y + 50), (842, y + 65)])
    return o + "</svg>"


CURVE = [(0, 1.362, 1.373), (2, 0.554, 0.565), (4, 0.35, 0.364), (6, 0.276, 0.292), (8, 0.215, 0.238),
         (10, 0.188, 0.217), (14, 0.146, 0.18), (18, 0.122, 0.162), (22, 0.112, 0.157), (26, 0.093, 0.139),
         (30, 0.082, 0.131), (35, 0.073, 0.122), (40, 0.067, 0.124), (45, 0.056, 0.111), (50, 0.051, 0.11),
         (55, 0.046, 0.108), (59, 0.042, 0.107)]
FEW = [(0, 2.354, 2.35), (20, 1.418, 1.681), (40, 0.895, 1.248), (60, 0.576, 0.965), (80, 0.392, 0.801),
       (100, 0.282, 0.702), (120, 0.214, 0.639), (140, 0.169, 0.597), (160, 0.137, 0.568), (180, 0.114, 0.547),
       (200, 0.097, 0.531), (220, 0.084, 0.519), (240, 0.074, 0.51), (260, 0.065, 0.503), (280, 0.058, 0.498)]


@fig("fig07-2")
def f07_2():
    W, H = 1000, 340
    o = head(W, H)
    for k, (data, title, xmax, note1) in enumerate([
            (CURVE, "1,078 TRAINING IMAGES", 60, "test accuracy 97.5%"),
            (FEW, "60 TRAINING IMAGES", 300, "train 100%, test 82.2%")]):
        x0, y0, w, h = 80 + k * 480, 40, 380, 220
        o += text(x0, 22, title, 9, 600, MUTED, anchor="start", spacing="1")
        o += axes(x0, y0, w, h, "epoch", "loss")
        X = lambda e: x0 + e / xmax * w  # noqa: E731
        Y = lambda v: y0 + h - min(v, 2.4) / 2.4 * h  # noqa: E731
        for v in (0, 0.8, 1.6, 2.4):
            o += line(x0, Y(v), x0 + w, Y(v), GRID) + text(x0 - 8, Y(v), f"{v:.1f}", 8.5, 500, MUTED, anchor="end")
        o += poly([(X(e), Y(t)) for e, t, _ in data], INK, 1.6)
        o += poly([(X(e), Y(v)) for e, _, v in data], ACCENT, 2.4)
        e, t, v = data[-1]
        o += text(X(e) - 4, Y(t) + 14, "train", 9, 600, INK, anchor="end")
        o += text(X(e) - 4, Y(v) - 14, "validation", 9, 600, ACCENT, anchor="end")
        if k == 1:
            o += line(X(e) + 8, Y(t), X(e) + 8, Y(v), WARN, 2) + text(X(e) + 14, (Y(t) + Y(v)) / 2, "gap", 9, 700, WARN, anchor="start")
        o += note(x0 + w / 2, 315, note1, ACCENT if k == 0 else WARN, 9.5, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    steps = ["Use", "Code", "Serve", "Math", "Data", "Model", "Network"]
    for i, s in enumerate(steps):
        x = 8 + i * 108
        o += node(x, 44, 90, 52, s, accent=True, size=12)
        if i < len(steps) - 1:
            o += path([(x + 90, 70), (x + 108, 70)], accent=True)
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
