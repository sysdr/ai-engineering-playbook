"""Part VI figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part6_figs.py      # writes book/figures/part6/*.svg
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403

OUT = HERE / "part6"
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
# ---------------------------------------------------------------- Chapter 52
@fig("fig52-1")
def f52_1():
    W, H = 1000, 430
    o = head(W, H)
    o += note(80, 30, "TEXT", MUTED, 9, weight=700)
    o += node(20, 45, 120, 54, "“Orders over”", size=10.5)
    o += path([(140, 72), (170, 72)])
    o += node(175, 45, 120, 54, "BPE tokens", "Listing 52.1", size=11)
    o += path([(295, 72), (325, 72)])
    o += node(330, 45, 150, 54, "embed + position", "wte[id] + wpe[t]", size=11)
    o += path([(405, 99), (405, 130)])
    o += group(250, 130, 500, 200, "TRANSFORMER BLOCK ×2 · LISTING 52.2")
    o += line(300, 160, 300, 315, ACCENT, 3)
    o += note(300, 322, "residual stream", ACCENT, 9, weight=600)
    o += node(340, 160, 120, 46, "layer norm", size=10.5)
    o += node(490, 160, 170, 46, "attention", "causal: past only", accent=True, size=11)
    o += path([(300, 183), (340, 183)], muted=True) + path([(460, 183), (490, 183)])
    o += path([(660, 183), (700, 183), (700, 215), (310, 215)], accent=True)
    o += tag(560, 228, "adds to the stream", ACCENT, 8.5)
    o += node(340, 250, 120, 46, "layer norm", size=10.5)
    o += node(490, 250, 170, 46, "MLP", "64 → 256 → 64", size=11)
    o += path([(300, 273), (340, 273)], muted=True) + path([(460, 273), (490, 273)])
    o += path([(660, 273), (700, 273), (700, 305), (310, 305)], accent=True)
    o += path([(405, 330), (405, 355)])
    o += node(330, 355, 150, 50, "final norm", size=11)
    o += path([(480, 380), (520, 380)])
    o += node(525, 355, 180, 50, "× wteᵀ (tied head)", size=11)
    o += path([(705, 380), (745, 380)])
    o += node(750, 350, 220, 60, "512 scores", "next-token probabilities", accent=True, size=11)
    o += note(870, 160, "136,448 parameters", INK, 10, weight=600)
    o += note(870, 182, "d = 64 · 4 heads · ctx 64", MUTED, 9)
    o += note(870, 204, "trains in 41 s on one CPU core", MUTED, 9)
    o += note(615, 418, "reuses the embedding table", MUTED, 8.5)
    return o + "</svg>"


@fig("fig52-2")
def f52_2():
    W, H = 1000, 360
    o = head(W, H)
    x0, y0, w, h = 70, 40, 470, 250
    X = lambda s: x0 + s / 1500 * w  # noqa: E731
    Y = lambda v: y0 + h - (v - 0.4) / (6.4 - 0.4) * h  # noqa: E731
    for v in (1, 2, 3, 4, 5, 6):
        o += line(x0, Y(v), x0 + w, Y(v)) + text(x0 - 10, Y(v), str(v), 9, 500, MUTED, anchor="end")
    o += line(x0, y0 + h, x0 + w, y0 + h, INK, 1.2) + line(x0, y0, x0, y0 + h, INK, 1.2)
    for s in (0, 500, 1000, 1500):
        o += text(X(s), y0 + h + 16, str(s), 9, 500, MUTED)
    train = [(0, 6.255), (100, 3.746), (200, 3.017), (300, 2.641), (400, 2.249), (500, 2.127), (600, 1.774),
             (700, 1.509), (800, 1.066), (900, 0.906), (1000, 0.686), (1100, 0.619), (1200, 0.557),
             (1300, 0.457), (1400, 0.485), (1499, 0.467)]
    held = [(0, 6.246), (100, 3.788), (200, 3.185), (300, 3.012), (400, 2.927), (500, 2.948), (600, 3.010),
            (700, 3.113), (800, 3.195), (900, 3.341), (1000, 3.479), (1100, 3.593), (1200, 3.652),
            (1300, 3.686), (1400, 3.696), (1499, 3.701)]
    o += poly([(X(s), Y(v)) for s, v in train], MUTED, 1.8)
    o += poly([(X(s), Y(v)) for s, v in held], ACCENT, 2.4)
    o += dot(X(400), Y(2.927)) + tag(X(640), Y(2.55), "best held-out: step 400", ACCENT, 9)
    o += tag(X(1150), Y(0.9), "train: memorizing", MUTED, 9)
    o += tag(X(1150), Y(3.95), "held-out: getting worse", ACCENT, 9)
    o += text(x0 + w / 2, y0 + h + 40, "training step (1,500-step run)", 10, 600, INK)
    o += text(x0, 22, "LOSS (LOWER IS BETTER) · 17K TRAINING TOKENS", 9, 600, MUTED, anchor="start", spacing="1")
    o += text(610, 22, "BEST HELD-OUT LOSS BY MODEL SIZE", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("136K params", 2.927), ("390K params", 2.957), ("865K params", 2.977)]
    for i, (lab, v) in enumerate(rows):
        y = 48 + i * 40
        o += text(720, y + 12, lab, 10, 500, INK, anchor="end")
        o += bar(730, y, (v - 2.5) * 400, 24, accent=i == 0)
        o += text(730 + (v - 2.5) * 400 + 8, y + 12, f"{v:.2f}", 9.5, 600, INK, anchor="start")
    o += note(800, 190, "6x the parameters, no better:", INK, 9.5, weight=600)
    o += note(800, 208, "the data is the limit, not the model", INK, 9.5, weight=600)
    o += note(800, 236, "(axis starts at 2.5)", MUTED, 8.5)
    return o + "</svg>"


@fig("fig52-3")
def f52_3():
    W, H = 1000, 330
    o = head(W, H)
    o += group(15, 15, 970, 300, "PART VI · SPOKE'S OWN MODELS, CHAPTER BY CHAPTER")
    o += store(35, 130, 130, 70, "help pages", "17K tokens")
    o += path([(165, 165), (195, 165)])
    o += node(200, 130, 140, 70, "SpokeGPT", "Ch. 52 · base", accent=True, size=12)
    o += path([(340, 165), (370, 165)], accent=True)
    o += node(375, 130, 135, 70, "router", "Ch. 53 · fine-tune", size=11)
    o += path([(510, 165), (540, 165)])
    o += node(545, 130, 135, 70, "corrected", "Ch. 55 · DPO, GRPO", size=11)
    o += path([(442, 130), (442, 70), (640, 70)])
    o += node(645, 50, 150, 40, "Ch. 56 better data", size=10, dashed=True)
    o += path([(795, 70), (812, 70), (812, 130)])
    o += node(715, 130, 125, 70, "student", "Ch. 57 · distill", size=11)
    o += path([(840, 150), (870, 150)]) + node(875, 125, 95, 44, "browser", "Ch. 62", size=10)
    o += path([(840, 185), (870, 185), (870, 215)]) + node(845, 215, 125, 44, "registry", "Ch. 59", size=10)
    o += path([(270, 200), (270, 240)])
    o += node(195, 240, 150, 48, "search embedder", "Ch. 54 · from base", size=10.5)
    o += node(375, 240, 135, 48, "sees photos", "Ch. 61 · from base", size=10.5)
    o += node(545, 240, 135, 48, "fast serving", "Ch. 58 · base", size=10.5)
    o += node(715, 240, 125, 48, "inside view", "Ch. 63 · router", size=10.5)
    o += note(100, 260, "Ch. 60: what GPUs", MUTED, 9, weight=600)
    o += note(100, 276, "this would need at scale", MUTED, 9, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 53
@fig("fig53-1")
def f53_1():
    W, H = 1000, 330
    o = head(W, H)
    o += node(30, 135, 90, 56, "x", "64 numbers", size=12)
    o += path([(120, 163), (170, 163), (170, 85), (240, 85)])
    o += path([(170, 163), (170, 245), (240, 245)], accent=True)
    o += node(245, 50, 230, 70, "W (frozen)", "64 × 64 = 4,096 weights", size=12)
    o += note(360, 136, "QLoRA: stored in 4 bits, 8x smaller", MUTED, 9)
    o += node(245, 215, 105, 60, "A", "64 × 4", accent=True, size=12)
    o += path([(350, 245), (375, 245)], accent=True)
    o += node(380, 215, 95, 60, "B", "4 × 64", accent=True, size=12)
    o += note(360, 292, "512 trainable · B starts at 0", ACCENT, 9, weight=600)
    o += path([(475, 85), (560, 85), (560, 150)])
    o += path([(475, 245), (560, 245), (560, 176)], accent=True)
    o += tag(520, 228, "× α / r", ACCENT, 9)
    o += f'<circle cx="560" cy="163" r="13" fill="#fff" stroke="{INK}" stroke-width="1.4"/>' + text(560, 164, "+", 13, 600)
    o += path([(573, 163), (625, 163)])
    o += node(630, 135, 100, 56, "y", size=12)
    o += group(760, 40, 220, 250, "AFTER TRAINING")
    o += note(870, 90, "merge: W ← W + A·B·α/r", INK, 9.5, weight=600)
    o += note(870, 115, "same outputs, no extra cost", MUTED, 9)
    o += line(780, 145, 960, 145)
    o += note(870, 175, "or keep A, B separate:", INK, 9.5, weight=600)
    o += note(870, 200, "one 46 KB adapter per task,", MUTED, 9)
    o += note(870, 220, "one shared base model", MUTED, 9)
    return o + "</svg>"


@fig("fig53-2")
def f53_2():
    W, H = 1000, 360
    o = head(W, H)
    rows = [("prompted base", 8.5, 8.8, 2.845), ("full fine-tune", 100, 53.5, 8.941),
            ("LoRA (q, v)", 72.5, 31.5, 4.378), ("LoRA (all)", 99.2, 37.8, 5.554), ("QLoRA (all)", 99.0, 39.0, 5.619)]
    o += text(20, 22, "ROUTER ACCURACY: SEEN WORDING VS NEW WORDING", 9, 600, MUTED, anchor="start", spacing="1")
    x0, sc = 160, 3.2
    for i, (lab, a, b, _) in enumerate(rows):
        y = 45 + i * 58
        o += text(x0 - 10, y + 22, lab, 10, 600, INK, anchor="end")
        o += bar(x0, y, a * sc, 20) + text(x0 + a * sc + 6, y + 10, f"{a:.0f}%" if a >= 10 else f"{a:.1f}%", 9, 500, MUTED, anchor="start")
        o += bar(x0, y + 22, b * sc, 20, accent=True) + text(x0 + b * sc + 6, y + 32, f"{b:.1f}%", 9, 700, ACCENT, anchor="start")
    o += line(x0 + 12.5 * sc, 38, x0 + 12.5 * sc, 330, WARN, 1, dashed=True)
    o += note(x0 + 12.5 * sc, 340, "chance 12.5%", WARN, 8.5)
    o += bar(600, 32, 14, 12) + note(620, 38, "seen", MUTED, 8.5, anchor="start")
    o += bar(660, 32, 14, 12, accent=True) + note(680, 38, "new wording", ACCENT, 8.5, anchor="start")
    o += text(760, 75, "WHAT IT FORGOT", 9, 600, MUTED, anchor="start", spacing="1")
    o += note(760, 95, "held-out loss on help pages", MUTED, 8.5, anchor="start")
    for i, (lab, _, _, l) in enumerate(rows):
        y = 110 + i * 40
        o += text(860, y + 10, lab, 9, 500, INK, anchor="end")
        o += bar(868, y, l * 12, 20, warn=l > 6.24) + text(868 + l * 12 + 4, y + 10, f"{l:.1f}", 8.5, 600, INK, anchor="start")
    o += note(870, 320, "6.2 = guessing", WARN, 8.5)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 54
@fig("fig54-1")
def f54_1():
    W, H = 1000, 370
    o = head(W, H)
    qs = ["send back a saddle", "brakes squeal", "pay in 4 parts", "charger blinks red"]
    ds = ["returns", "brakes", "financing", "battery care"]
    hard = ["exchanges", "service menu", "gift cards", "e-bike classes"]
    x0, y0, cw, ch = 250, 80, 82, 52
    o += text(x0 + 2 * cw, 30, "POSITIVE CHUNKS (ONE PER DOC)", 9, 600, MUTED, spacing="1")
    o += text(x0 + 4 * cw + 2 * cw, 30, "HARD NEGATIVES", 9, 600, WARN, spacing="1")
    for j, d in enumerate(ds + hard):
        o += text(x0 + j * cw + cw / 2, 58, d, 8.5, 500, INK if j < 4 else WARN)
    for i, q in enumerate(qs):
        y = y0 + i * ch
        o += text(x0 - 12, y + ch / 2, q, 10, 600, INK, anchor="end")
        for j in range(8):
            x = x0 + j * cw
            if i == j:
                o += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="4" fill="{ACCENT_BG}" stroke="{ACCENT}" stroke-width="2"/>'
                o += text(x + cw / 2, y + ch / 2, "pull ↑", 9, 700, ACCENT)
            elif j == i + 4:
                o += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="4" fill="#FFF4EC" stroke="{WARN}" stroke-width="1.4"/>'
                o += text(x + cw / 2, y + ch / 2, "push ↓", 9, 700, WARN)
            else:
                o += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="4" fill="#fff" stroke="{FAINT}" stroke-width="1"/>'
                o += text(x + cw / 2, y + ch / 2, "push", 8.5, 500, MUTED)
    o += line(x0 + 4 * cw, y0 - 10, x0 + 4 * cw, y0 + 4 * ch + 6, INK, 1.2, dashed=True)
    o += note(x0 + 2 * cw, y0 + 4 * ch + 22, "the other queries' docs are free negatives", MUTED, 9)
    o += note(x0 + 6 * cw, y0 + 4 * ch + 22, "near misses the untuned model ranked high", WARN, 9)
    o += note(120, 350, "each row is a 1-in-8 quiz: softmax over the similarities, cross-entropy on the right column", INK, 9.5, anchor="start", weight=600)
    return o + "</svg>"


@fig("fig54-2")
def f54_2():
    W, H = 1000, 330
    o = head(W, H)
    o += text(20, 22, "TOP-3 RECALL ON 50 LABELED CUSTOMER QUESTIONS (CH. 16)", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("BM25 keyword search", 88), ("LSA (Ch. 16)", 86), ("LSA + query adapter", 86),
            ("hybrid: tuned + BM25", 60), ("SpokeGPT tuned, in-batch", 40), ("tuned + hard negatives", 30),
            ("SpokeGPT untuned", 26)]
    o += hbars(20, 45, rows, 4.6, h=26, gap=11, label_w=230, fmt="{}%", top=0, warn_rows=(3,))
    o += group(730, 45, 250, 250, "WHAT THE ROWS SAY")
    o += note(855, 90, "tuning SpokeGPT: 26% → 40%", ACCENT, 9.5, weight=600)
    o += note(855, 110, "the method works", MUTED, 9)
    o += note(855, 150, "keyword search: 88%", INK, 9.5, weight=600)
    o += note(855, 170, "a weak base stays weak", MUTED, 9)
    o += note(855, 210, "fusing in the weak one", WARN, 9.5, weight=600)
    o += note(855, 230, "drags BM25 down to 60%", WARN, 9.5, weight=600)
    o += note(855, 262, "measure the baseline first", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 55
@fig("fig55-1")
def f55_1():
    W, H = 1000, 380
    o = head(W, H)
    o += group(15, 15, 970, 165, "DPO · LEARN FROM PAIRS")
    o += node(35, 60, 170, 90, "staff correction", "ticket · right · wrong", size=11)
    o += path([(205, 105), (240, 105)])
    o += node(245, 45, 170, 52, "policy", "log p(right), log p(wrong)", accent=True, size=11)
    o += node(245, 112, 170, 52, "frozen reference", "same, never updated", size=11)
    o += path([(415, 71), (455, 71), (455, 95)], accent=True) + path([(415, 138), (455, 138), (455, 115)])
    o += node(460, 78, 200, 54, "margin", "how much more we now prefer right", size=11)
    o += path([(660, 105), (700, 105)])
    o += node(705, 78, 260, 54, "loss = −log σ(β · margin)", "β: how far it may move", accent=True, size=11)
    o += group(15, 195, 970, 170, "GRPO · LEARN FROM A CHECKER")
    o += node(35, 245, 130, 70, "ticket", size=12)
    o += path([(165, 280), (200, 280)])
    o += node(205, 235, 170, 90, "sample 8 answers", "from the policy", accent=True, size=11)
    o += path([(375, 280), (410, 280)])
    o += node(415, 235, 160, 90, "checker", "1 if right, else 0", size=11)
    o += path([(575, 280), (610, 280)])
    o += node(615, 235, 160, 90, "advantage", "reward − group mean", size=11)
    o += path([(775, 280), (810, 280)])
    o += node(815, 235, 150, 90, "update", "+ KL to reference", accent=True, size=11)
    o += note(495, 345, "all 8 right or all 8 wrong: no signal, skip", WARN, 9, weight=600)
    return o + "</svg>"


@fig("fig55-2")
def f55_2():
    W, H = 1000, 350
    o = head(W, H)
    rows = [("router as shipped", 51.0, 53.5, 71), ("SFT on the fixes", 88.2, 39.5, 72), ("DPO, β 0.1", 78.8, 42.8, 73),
            ("GRPO, checks correct", 65.5, 39.8, 84), ("GRPO, checks format", 44.2, 34.8, 96)]
    o += text(20, 22, "ACCURACY ON CORRECTED WORDING VS WORDING NOBODY CORRECTED", 9, 600, MUTED, anchor="start", spacing="1")
    x0, sc = 190, 3.6
    for i, (lab, a, b, v) in enumerate(rows):
        y = 45 + i * 58
        o += text(x0 - 10, y + 22, lab, 10, 600, INK, anchor="end")
        o += bar(x0, y, a * sc, 20, accent=True) + text(x0 + a * sc + 6, y + 10, f"{a:.0f}%", 9, 700, ACCENT, anchor="start")
        o += bar(x0, y + 22, b * sc, 20, warn=True) + text(x0 + b * sc + 6, y + 32, f"{b:.0f}%", 9, 600, WARN, anchor="start")
    o += bar(560, 30, 14, 12, accent=True) + note(580, 36, "corrected wording", ACCENT, 8.5, anchor="start")
    o += bar(560, 50, 14, 12, warn=True) + note(580, 56, "never-corrected wording", WARN, 8.5, anchor="start")
    o += group(720, 80, 260, 240, "REWARD HACKING")
    o += note(850, 120, "reward checks only the format", INK, 9.5, weight=600)
    o += note(850, 150, "reward: 74% → 100%", OK, 10, weight=700)
    o += note(850, 175, "accuracy: 51% → 44%", WARN, 10, weight=700)
    o += note(850, 215, "the model learned to say", MUTED, 9)
    o += note(850, 233, "an intent, any intent", MUTED, 9)
    o += note(850, 275, "a checker gets exactly", INK, 9.5, weight=600)
    o += note(850, 293, "what it asks for", INK, 9.5, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 56
@fig("fig56-1")
def f56_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 110, 130, 76, "tickets", "1,600 labeled", size=11)
    o += path([(145, 148), (175, 148)])
    o += node(180, 110, 140, 76, "+ rewrites", "1,600 synthetic", accent=True, size=11)
    o += path([(320, 148), (350, 148)])
    o += node(355, 110, 150, 76, "near-dup filter", "MinHash + LSH", accent=True, size=11)
    o += note(430, 205, "3,200 → 1,237", INK, 10, weight=700)
    o += note(430, 223, "61% were near-copies", MUTED, 9)
    o += path([(505, 148), (535, 148)])
    o += node(540, 110, 150, 76, "5-gram filter", "vs the test set", accent=True, size=11)
    o += note(615, 205, "caught 189 of 200 leaks", INK, 10, weight=700)
    o += path([(690, 148), (720, 148)])
    o += node(725, 110, 140, 76, "fuzzy filter", "character 4-grams", accent=True, size=11)
    o += note(795, 205, "caught the last 11", INK, 10, weight=700)
    o += note(795, 223, "(typos broke the 5-grams)", MUTED, 9)
    o += path([(865, 148), (895, 148)])
    o += node(900, 110, 85, 76, "train", "1,211", size=11)
    o += node(470, 25, 180, 44, "200 leaked test tickets", size=10, dashed=True)
    o += path([(560, 69), (560, 108)], muted=True, dashed=True)
    o += note(500, 270, "every filter is measured: how many it removed, and how many of those it should have", OK, 9.5, weight=600)
    return o + "</svg>"


@fig("fig56-2")
def f56_2():
    W, H = 1000, 320
    o = head(W, H)
    o += text(20, 22, "ROUTER ACCURACY ON NEW WORDING, SAME TRAINING STEPS", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("original (Ch. 53)", 53.5), ("+ synthetic rewrites", 45.0), ("+ near-duplicates removed", 53.8),
            ("+ leaked test wording", 99.2), ("+ 5-gram decontamination", 68.5), ("+ fuzzy match too", 56.5)]
    o += hbars(20, 45, rows, 5.0, h=28, gap=12, label_w=230, fmt="{}%", warn_rows=(3, 4))
    o += line(250 + 53.5 * 5, 38, 250 + 53.5 * 5, 285, INK, 1, dashed=True)
    o += note(250 + 53.5 * 5, 300, "honest baseline", MUTED, 8.5)
    o += note(870, 180, "inflated by leaked", WARN, 9.5, weight=600)
    o += note(870, 198, "test wording", WARN, 9.5, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 57
@fig("fig57-1")
def f57_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 105, 120, 80, "ticket", "refund, new wording", size=11)
    o += path([(135, 145), (175, 145)])
    o += node(180, 95, 170, 100, "teacher", "router · 136K params", size=12)
    o += note(265, 178, "14.8 ms per ticket", MUTED, 9)
    o += path([(350, 145), (390, 145)])
    o += group(395, 30, 300, 230, "WHAT THE STUDENT LEARNS FROM")
    rows = [("refund", 0.55), ("returns", 0.30), ("order", 0.10), ("other", 0.05)]
    for i, (lab, v) in enumerate(rows):
        y = 75 + i * 30
        o += text(470, y + 9, lab, 9.5, 500, INK, anchor="end")
        o += bar(480, y, v * 260, 18, accent=i == 0)
    o += note(545, 210, "soft labels, temperature 2:", INK, 9.5, weight=600)
    o += note(545, 228, "“refund, but returns is close”", MUTED, 9)
    o += note(545, 248, "a hard label says only “refund”", WARN, 9)
    o += path([(695, 145), (735, 145)], accent=True)
    o += node(740, 95, 150, 100, "student", "31K params · 1 layer", accent=True, size=12)
    o += note(815, 178, "0.18 ms per ticket", ACCENT, 9, weight=600)
    o += path([(890, 145), (925, 145)])
    o += node(930, 115, 60, 60, "ship", size=11)
    return o + "</svg>"


@fig("fig57-2")
def f57_2():
    W, H = 1000, 300
    o = head(W, H)
    o += text(20, 22, "ACCURACY ON NEW WORDING · SAME 30,824-PARAMETER STUDENT, THREE TEACHING SIGNALS", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("teacher (136K params)", 53.5), ("student, true labels", 18.5), ("student, teacher's answers", 38.2), ("student, teacher's soft labels", 44.0)]
    o += hbars(20, 50, rows, 7.0, h=30, gap=16, label_w=230, fmt="{}%", top=0, warn_rows=(1,))
    o += bar(250, 50 + 3 * 46, 44.0 * 7, 30, accent=True) + text(250 + 44 * 7 + 8, 50 + 3 * 46 + 15, "44.0%", 9.5, 600, INK, anchor="start")
    o += group(720, 45, 265, 180, "SIZE AND SPEED")
    o += note(852, 85, "teacher: 553 KB · 14.8 ms", INK, 9.5, weight=600)
    o += note(852, 110, "student: 128 KB · 0.18 ms", ACCENT, 9.5, weight=700)
    o += note(852, 150, "82x faster, 4.3x smaller", INK, 9.5, weight=600)
    o += note(852, 175, "keeps 82% of the accuracy", INK, 9.5, weight=600)
    o += note(852, 205, "on wording neither saw", MUTED, 9)
    o += note(500, 270, "the teacher labels 1,600 extra unlabeled tickets, and its soft labels carry more per ticket", OK, 9.5, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 58
@fig("fig58-1")
def f58_1():
    W, H = 1000, 330
    o = head(W, H)
    o += group(15, 15, 470, 300, "WITHOUT A CACHE")
    o += group(515, 15, 470, 300, "WITH A KV CACHE")
    for gx, cached in [(35, False), (535, True)]:
        for step in range(4):
            y = 60 + step * 52
            n = 4 + step
            for k in range(n):
                x = gx + k * 46
                new = k == n - 1
                acc = new or not cached
                o += f'<rect x="{x}" y="{y}" width="40" height="30" fill="{ACCENT_BG if acc else "#fff"}" stroke="{ACCENT if acc else FAINT}" stroke-width="1.2"/>'
            o += note(gx + 400, y + 19, f"{n if not cached else 1} computed", ACCENT if cached else WARN, 9, weight=600)
    o += note(250, 290, "every step recomputes keys and values for all tokens", WARN, 9, weight=600)
    o += note(750, 275, "old keys and values are read from memory;", INK, 9, weight=600)
    o += note(750, 293, "only the new token is computed · about 3x faster here", ACCENT, 9, weight=600)
    return o + "</svg>"


@fig("fig58-2")
def f58_2():
    W, H = 1000, 320
    o = head(W, H)
    o += group(15, 15, 970, 135, "STATIC BATCHING · THE BATCH WAITS FOR ITS LONGEST REPLY")
    o += group(15, 165, 970, 140, "CONTINUOUS BATCHING · A FINISHED SLOT TAKES THE NEXT REQUEST AT ONCE")
    lens = [7, 3, 5, 2]
    for r, L in enumerate(lens):
        y = 50 + r * 22
        o += bar(120, y, L * 60, 16, accent=True)
        o += bar(120 + L * 60, y, (7 - L) * 60, 16, hatch=True)
        o += note(105, y + 9, f"slot {r+1}", MUTED, 8.5, anchor="end")
    o += bar(120 + 7 * 60 + 10, 50, 300, 82, warn=True)
    o += note(120 + 7 * 60 + 160, 92, "next batch waits", WARN, 9.5, weight=600)
    seqs = [[7, 4], [3, 5, 3], [5, 4, 2], [2, 6, 3]]
    for r, s in enumerate(seqs):
        y = 200 + r * 22
        x = 120
        o += note(105, y + 9, f"slot {r+1}", MUTED, 8.5, anchor="end")
        for j, L in enumerate(s):
            o += bar(x, y, L * 60 - 4, 16, accent=j % 2 == 0)
            x += L * 60
    o += note(500, 150 - 6, "hatched: a GPU slot doing nothing", MUTED, 8.5)
    o += note(880, 232, "no slot sits idle", ACCENT, 9.5, weight=700)
    o += note(880, 250, "8 slots: 142 → 314", MUTED, 9)
    o += note(880, 268, "tokens per second", MUTED, 9)
    return o + "</svg>"


@fig("fig58-3")
def f58_3():
    W, H = 1000, 280
    o = head(W, H)
    o += text(20, 22, "SAME MODEL, SAME 8 REQUESTS PER SECOND", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("static, 8 slots", 142, 136.7), ("continuous, 8 slots", 314, 32.9), ("static, 32 slots", 395, 17.9), ("continuous, 32 slots", 490, 6.2)]
    o += text(320, 48, "tokens per second (higher is better)", 9.5, 600, INK)
    o += text(770, 48, "p95 latency, seconds (lower is better)", 9.5, 600, INK)
    for i, (lab, tps, p95) in enumerate(rows):
        y = 65 + i * 48
        o += text(170, y + 15, lab, 10, 600, INK, anchor="end")
        o += bar(180, y, tps * 0.55, 30, accent=i % 2 == 1) + text(180 + tps * 0.55 + 6, y + 15, str(tps), 9.5, 600, INK, anchor="start")
        o += bar(600, y, p95 * 2.3, 30, accent=i % 2 == 1, warn=i == 0) + text(600 + p95 * 2.3 + 6, y + 15, f"{p95:g}", 9.5, 600, INK, anchor="start")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 59
@fig("fig59-1")
def f59_1():
    W, H = 1000, 320
    o = head(W, H)
    o += node(15, 60, 140, 80, "training run", "config · data hash", size=11)
    o += path([(155, 100), (190, 100)])
    o += store(195, 55, 150, 90, "tracker", "params · metrics · files", accent=True)
    o += path([(345, 100), (380, 100)])
    o += node(385, 55, 160, 90, "registry", "versions v1, v2, …", size=11)
    o += path([(545, 100), (580, 100)])
    o += diamond(655, 100, 150, 90, "promotion gate", accent=True)
    o += path([(730, 100), (770, 100)])
    o += node(775, 55, 200, 90, "production", "v1 router serves tickets", size=11)
    o += note(655, 165, "fails: stays in registry", WARN, 9, weight=600)
    o += path([(875, 145), (875, 205)])
    o += node(775, 210, 200, 80, "drift monitor", "PSI on inputs and outputs", accent=True, size=11)
    o += path([(775, 250), (90, 250), (90, 142)], muted=True, dashed=True)
    o += note(430, 240, "alert: retrain on fresh tickets, then back through the gate", MUTED, 9, weight=600)
    o += note(500, 300, "every model in production can be traced back to the run, data and code that made it", OK, 9.5, weight=600)
    return o + "</svg>"


@fig("fig59-2")
def f59_2():
    W, H = 1000, 300
    o = head(W, H)
    o += text(20, 22, "DRIFT ON THE PRODUCTION ROUTER · SHIPPING-DEADLINE TRAFFIC FROM DAY 5", 9, 600, MUTED, anchor="start", spacing="1")
    x0, y0, w, h = 90, 50, 560, 200
    psi = [0.0, 0.0, 0.0, 0.0, 0.701, 0.643, 0.628]
    acc = [100, 100, 100, 100, 50, None, None]
    o += line(x0, y0 + h, x0 + w, y0 + h, INK) + line(x0, y0, x0, y0 + h, INK)
    ty = y0 + h - 0.25 * h / 0.8
    o += line(x0, ty, x0 + w, ty, WARN, 1.2, dashed=True) + note(x0 + 8, ty - 6, "alert at 0.25", WARN, 9, anchor="start", weight=600)
    pts = [(x0 + 40 + i * 80, y0 + h - v * h / 0.8) for i, v in enumerate(psi)]
    o += poly(pts)
    for i, (x, y) in enumerate(pts):
        o += dot(x, y) + note(x, y0 + h + 18, f"day {i+1}", MUTED, 9)
    o += note(x0 - 10, y0 + 5, "0.8", MUTED, 8.5, anchor="end") + note(x0 - 10, y0 + h, "0", MUTED, 8.5, anchor="end")
    o += note(pts[4][0] - 12, pts[4][1] - 6, "intent PSI 0.70", ACCENT, 9.5, anchor="end", weight=700)
    o += group(720, 50, 265, 200, "WHAT THE ALERT MEANT")
    o += note(852, 90, "days 1 to 4: accuracy 100%", INK, 9.5, weight=600)
    o += note(852, 120, "day 5: accuracy 50%", WARN, 10, weight=700)
    o += note(852, 160, "PSI needs no labels:", INK, 9.5, weight=600)
    o += note(852, 180, "it fires the same day,", MUTED, 9)
    o += note(852, 198, "before anyone grades a ticket", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 60
@fig("fig60-1")
def f60_1():
    W, H = 1000, 330
    o = head(W, H)
    o += text(20, 22, "MEMORY NEEDED TO SERVE 40 CHATS (FP8 WEIGHTS + KV CACHE) VS ONE GPU", 9, 600, MUTED, anchor="start", spacing="1")
    sc = 2.4
    rows = [("8B dense", 8, 17), ("70B dense", 71, 43), ("120B MoE, 5B active", 117, 10)]
    for i, (lab, wgt, kv) in enumerate(rows):
        y = 55 + i * 60
        o += text(190, y + 17, lab, 10, 600, INK, anchor="end")
        o += bar(200, y, wgt * sc, 34, accent=True) + bar(200 + wgt * sc, y, kv * sc, 34, hatch=True)
        o += tag(200 + (wgt + kv) * sc + 8, y + 17, f"≈{wgt + kv} GB", INK, 9.5, anchor="start")
    for gb, name in [(48, "L40S 48"), (80, "H100 80"), (141, "H200 141"), (192, "MI300X 192"), (288, "B300 288")]:
        x = 200 + gb * sc
        o += line(x, 45, x, 245, MUTED, 1, dashed=True) + note(x, 262, name, MUTED, 8.5)
    o += bar(200, 285, 14, 12, accent=True) + note(220, 291, "weights", ACCENT, 8.5, anchor="start")
    o += bar(300, 285, 14, 12, hatch=True) + note(320, 291, "KV cache: 40 chats × 3,300 tokens", MUTED, 8.5, anchor="start")
    return o + "</svg>"


@fig("fig60-2")
def f60_2():
    W, H = 1000, 300
    o = head(W, H)
    o += group(15, 15, 470, 270, "DECODING ONE TOKEN · MEMORY-BOUND")
    o += store(40, 60, 130, 90, "HBM", "read every step")
    o += path([(170, 105), (240, 105)], accent=True)
    o += note(205, 92, "3.35 TB/s", ACCENT, 9, weight=700)
    o += node(245, 60, 210, 90, "tensor cores", "mostly waiting", size=11)
    o += note(250, 190, "tokens/s ≈ bandwidth ÷ bytes read per token", INK, 10, weight=700)
    o += note(250, 215, "batching reuses each byte read for many chats", MUTED, 9)
    o += note(250, 240, "so the bill is set by memory, not FLOPs", MUTED, 9)
    o += group(515, 15, 470, 270, "PREFILL AND TRAINING · COMPUTE-BOUND")
    o += store(540, 60, 140, 90, "HBM", "weights read once")
    o += path([(680, 105), (740, 105)])
    o += node(745, 60, 210, 90, "tensor cores", "busy on thousands of tokens", accent=True, size=11)
    o += note(750, 190, "time ≈ FLOPs ÷ (peak × utilization)", INK, 10, weight=700)
    o += note(750, 215, "training ≈ 6 × parameters × tokens FLOPs", MUTED, 9)
    o += note(750, 240, "first-token latency grows with the prompt", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 61
@fig("fig61-1")
def f61_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 90, 120, 120, "photo", "32 × 32 wheel", size=11)
    o += path([(135, 150), (170, 150)])
    o += group(175, 60, 160, 180, "16 PATCHES")
    for r in range(4):
        for c in range(4):
            o += f'<rect x="{205 + c * 26}" y="{95 + r * 26}" width="22" height="22" fill="#fff" stroke="{INK}" stroke-width="1"/>'
    o += path([(335, 150), (370, 150)])
    o += node(375, 100, 150, 100, "vision encoder", "patch → vector", accent=True, size=11)
    o += path([(525, 150), (560, 150)])
    o += node(565, 100, 130, 100, "projector", "into the LLM's", size=11)
    o += note(630, 180, "embedding space", MUTED, 9)
    o += path([(695, 150), (730, 150)])
    o += node(735, 100, 160, 100, "language model", "image tokens + text", size=11)
    o += path([(895, 150), (925, 150)])
    o += node(930, 115, 60, 70, "label", size=10)
    o += note(450, 270, "the LLM never sees pixels: it sees 16 extra tokens, made to look like words", OK, 9.5, weight=600)
    o += note(450, 70, "trained here", ACCENT, 9, weight=600)
    o += note(815, 70, "frozen, or LoRA", MUTED, 9, weight=600)
    return o + "</svg>"


@fig("fig61-2")
def f61_2():
    W, H = 1000, 280
    o = head(W, H)
    o += text(20, 22, "WHEEL-DAMAGE ACCURACY · FOUR CLASSES, CHANCE IS 25%", 9, 600, MUTED, anchor="start", spacing="1")
    rows = [("untrained", 28.2), ("encoder only, LLM frozen", 57.8), ("encoder + LoRA on the LLM", 68.8)]
    o += hbars(20, 50, rows, 5.5, h=30, gap=16, label_w=230, fmt="{}%", warn_rows=(0,))
    o += line(250 + 25 * 5.5, 42, 250 + 25 * 5.5, 190, INK, 1, dashed=True) + note(250 + 25 * 5.5, 205, "chance", MUTED, 8.5)
    o += group(720, 45, 265, 170, "WHERE IT STILL FAILS")
    o += note(852, 85, "broken spoke → “no damage”", WARN, 10, weight=700)
    o += note(852, 110, "69 of 100 confusions", INK, 9.5, weight=600)
    o += note(852, 150, "a thin spoke is a few pixels", MUTED, 9)
    o += note(852, 170, "in a 32 × 32 image: resolution", MUTED, 9)
    o += note(852, 190, "limits what any model can see", MUTED, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 62
@fig("fig62-1")
def f62_1():
    W, H = 1000, 300
    o = head(W, H)
    o += node(15, 100, 150, 90, "student weights", "float32 · 127.7 KB", size=11)
    o += path([(165, 145), (200, 145)])
    o += node(205, 100, 150, 90, "int8 per column", "+ tokenizer merges", accent=True, size=11)
    o += note(280, 210, "JSON · 47.8 KB", INK, 9.5, weight=600)
    o += path([(355, 145), (390, 145)])
    o += node(395, 100, 130, 90, "gzip", "34.6 KB on the wire", size=11)
    o += path([(525, 145), (560, 145)])
    o += group(565, 40, 420, 210, "THE CUSTOMER'S BROWSER")
    o += node(590, 90, 170, 110, "router.js", "6.7 KB · tokenizer + forward pass", accent=True, size=11)
    o += path([(760, 145), (795, 145)])
    o += node(800, 90, 160, 110, "route", "0.69 ms · no server", size=11)
    o += note(775, 232, "parity check: 100% same route as Python on 402 tickets", OK, 9, weight=600)
    o += note(280, 60, "same accuracy: 44.0%", MUTED, 9, weight=600)
    return o + "</svg>"


@fig("fig62-2")
def f62_2():
    W, H = 1000, 240
    o = head(W, H)
    o += group(15, 15, 470, 210, "PUT IT ON THE DEVICE WHEN")
    for i, s in enumerate(["the model is small (MBs, or one small LLM)", "latency or offline use matters",
                           "data should not leave the device", "a wrong answer is cheap to fix"]):
        o += note(40, 65 + i * 50, "✓ " + s, OK, 10, anchor="start", weight=600)
    o += group(515, 15, 470, 210, "KEEP IT ON THE SERVER WHEN")
    for i, s in enumerate(["the model is large or changes weekly", "you need logs to debug and evaluate",
                           "the weights are your advantage", "devices vary too much to test"]):
        o += note(540, 65 + i * 50, "✗ " + s, WARN, 10, anchor="start", weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 63
@fig("fig63-1")
def f63_1():
    W, H = 1000, 350
    o = head(W, H)
    o += text(20, 22, "WHERE IS THE INTENT? A LINEAR PROBE READ AT EACH POINT IN THE RESIDUAL STREAM", 9, 600, MUTED, anchor="start", spacing="1")
    xs = [140, 400, 660]
    labs = [("embedding", 18.5, 19.0), ("after layer 0", 25.8, 47.8), ("after layer 1", 43.2, 57.0)]
    o += path([(40, 120), (900, 120)], accent=True, width=2.2)
    o += note(40, 108, "residual stream", ACCENT, 9, anchor="start", weight=700)
    o += node(250, 95, 90, 50, "layer 0", size=11) + node(510, 95, 90, 50, "layer 1", size=11)
    o += node(905, 95, 80, 50, "head", size=11)
    for x, (lab, b, r) in zip(xs, labs):
        o += dot(x, 120, 6)
        o += path([(x, 128), (x, 145)], muted=True)
        o += note(x, 160, lab, INK, 10, weight=600)
        o += bar(x - 60, 330 - b * 1.9, 50, b * 1.9) + note(x - 35, 323 - b * 1.9, f"{b}%", INK, 9)
        o += bar(x + 10, 330 - r * 1.9, 50, r * 1.9, accent=True) + note(x + 35, 323 - r * 1.9, f"{r}%", ACCENT, 9, weight=700)
    o += line(60, 330, 760, 330, INK)
    o += bar(800, 230, 14, 12) + note(820, 236, "base model", INK, 8.5, anchor="start")
    o += bar(800, 252, 14, 12, accent=True) + note(820, 258, "fine-tuned router", ACCENT, 8.5, anchor="start")
    return o + "</svg>"


@fig("fig63-2")
def f63_2():
    W, H = 1000, 300
    o = head(W, H)
    o += text(20, 22, "STEERING: ADD α × (REFUND MEAN − ORDER MEAN) TO LAYER 0'S OUTPUT ON ORDER TICKETS", 9, 600, MUTED, anchor="start", spacing="1")
    x0, y0, w, h = 90, 50, 560, 190
    al = [0, 0.25, 0.5, 0.75, 1.0, 1.5]
    order = [100, 98, 96, 72, 0, 0]
    refund = [0, 2, 4, 28, 94, 92]
    o += line(x0, y0 + h, x0 + w, y0 + h, INK) + line(x0, y0, x0, y0 + h, INK)
    X = lambda a: x0 + 20 + a / 1.5 * (w - 40)
    Y = lambda v: y0 + h - v / 100 * h
    o += poly([(X(a), Y(v)) for a, v in zip(al, order)], INK) + poly([(X(a), Y(v)) for a, v in zip(al, refund)])
    for a, v1, v2 in zip(al, order, refund):
        o += dot(X(a), Y(v1), fill=INK) + dot(X(a), Y(v2)) + note(X(a), y0 + h + 18, f"α {a:g}", MUTED, 9)
    o += note(x0 - 10, y0 + 5, "100%", MUTED, 8.5, anchor="end") + note(x0 - 10, y0 + h, "0", MUTED, 8.5, anchor="end")
    o += note(X(0.25), Y(82), "routed to order", INK, 9.5, weight=600)
    o += note(X(1.25), Y(94) - 12, "routed to refund", ACCENT, 9.5, weight=700)
    o += group(720, 50, 265, 190, "WHAT IT SHOWS")
    o += note(852, 90, "one direction in one layer", INK, 9.5, weight=600)
    o += note(852, 110, "flips 94% of routes", INK, 9.5, weight=600)
    o += note(852, 150, "the switch is sharp:", MUTED, 9)
    o += note(852, 170, "72% stay at α 0.75, 0% at 1.0", MUTED, 9)
    o += note(852, 205, "a probe found it; steering", OK, 9, weight=600)
    o += note(852, 223, "proved the model uses it", OK, 9, weight=600)
    return o + "</svg>"


# ---------------------------------------------------------------- Part opener
@fig("open")
def f_open():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    o += node(10, 44, 100, 52, "Data", accent=True) + path([(110, 70), (140, 70)], accent=True)
    o += node(146, 44, 100, 52, "Train", accent=True) + path([(246, 70), (276, 70)], accent=True)
    o += node(282, 44, 100, 52, "Distill", accent=True) + path([(382, 70), (412, 70)], accent=True)
    o += node(418, 44, 100, 52, "Serve", accent=True) + path([(518, 70), (548, 70)], accent=True)
    o += node(554, 44, 100, 52, "Monitor", accent=True) + path([(654, 70), (684, 70)], accent=True)
    o += node(690, 44, 66, 52, "Look", accent=True)
    o += path([(604, 96), (604, 128), (60, 128), (60, 102)], accent=True)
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
