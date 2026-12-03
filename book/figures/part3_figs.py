"""Part III figures, drawn in the book's line-art style (see linekit.py).

    python book/figures/part3_figs.py      # writes book/figures/part3/*.svg
"""
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *          # noqa: E402,F403
from figures import doc_glyph  # noqa: E402

OUT = HERE / "part3"
FIGS = {}


def fig(name):
    def deco(f):
        FIGS[name] = f
        return f
    return deco


def dot(x, y, r=6, fill=INK, stroke=None):
    s = f' stroke="{stroke}" stroke-width="1.4"' if stroke else ""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{s}/>'


def ring(x, y, r, color=ACCENT, dashed=False, width=1.4):
    da = ' stroke-dasharray="5 4"' if dashed else ""
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width="{width}"{da}/>'


def end_state(x, y):
    return f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{INK}" stroke-width="1.4"/><circle cx="{x}" cy="{y}" r="6" fill="{INK}"/>'


def bars(x0, y0, h, items, maxv, bw=46, gap=34, fmt="{:.2f}", accent_idx=()):
    """Vertical bar chart. items = [(label, value)]."""
    o = f'<line x1="{x0-10}" y1="{y0}" x2="{x0 + len(items)*(bw+gap)}" y2="{y0}" stroke="{INK}" stroke-width="1.4"/>'
    for i, (lab, v) in enumerate(items):
        x = x0 + i * (bw + gap)
        bh = h * v / maxv
        acc = i in accent_idx
        o += f'<rect x="{x}" y="{y0-bh}" width="{bw}" height="{bh}" fill="{ACCENT_BG if acc else GRID}" stroke="{ACCENT if acc else INK}" stroke-width="{2.2 if acc else 1.2}"/>'
        o += text(x + bw/2, y0 - bh - 14, fmt.format(v), 10.5, 600, ACCENT if acc else INK, family=MONO)
        o += text(x + bw/2, y0 + 18, lab, 10, 500, MUTED)
    return o


# ---------------------------------------------------------------- Chapter 16
@fig("fig16-1")
def f16_1():
    W, H = 1000, 360
    o = head(W, H)
    o += group(20, 20, 960, 140, "INDEX TIME · once per document")
    o += f'<g>{doc_glyph(48, 70)}{doc_glyph(56, 64)}{doc_glyph(64, 58)}</g>' + text(78, 132, "help center", 10, 500, MUTED)
    o += path([(100, 92), (150, 92)])
    o += node(156, 62, 150, 60, "Embedder", "model + version", accent=True)
    o += path([(306, 92), (420, 92)], accent=True) + tag(363, 120, "[0.12, -0.4, …]", ACCENT, 9)
    o += store(426, 52, 180, 86, "Vector index", "vectors + fingerprint", accent=True)
    o += group(20, 190, 960, 150, "QUERY TIME · every search")
    o += node(48, 240, 140, 56, "“chain keeps", "falling off”")
    o += path([(188, 268), (230, 268)])
    o += node(236, 240, 150, 56, "Same embedder", "same version", accent=True)
    o += path([(386, 268), (516, 268), (516, 144)], accent=True) + tag(526, 210, "nearest k", ACCENT, 10, anchor="start")
    o += node(690, 62, 220, 60, "Fingerprint check", "refuse a mismatch", dashed=True)
    o += path([(606, 92), (684, 92)], muted=True, dashed=True)
    o += path([(606, 112), (660, 112), (660, 240)], accent=True)
    o += node(580, 246, 190, 56, "Top 10 articles", "with similarity")
    o += path([(770, 274), (830, 274)])
    o += node(836, 246, 124, 56, "recall@10", "on 50 questions", accent=True)
    return o + "</svg>"


@fig("fig16-2")
def f16_2():
    W, H = 1000, 400
    o = head(W, H)
    o += f'<rect x="30" y="30" width="520" height="340" rx="10" fill="#FAFBFC" stroke="{FAINT}"/>'
    o += text(46, 48, "MEANING SPACE (2 of 384 dimensions)", 9, 600, MUTED, anchor="start", spacing="1.2")
    pts = [(150, 130, "derailleur adjustment", "start"), (205, 175, "chain drops", "start"), (135, 190, "shifting skips", "end"),
           (390, 120, "return window", "start"), (430, 160, "refunds", "start"), (350, 300, "battery care", "start"),
           (410, 330, "winter storage", "start")]
    for x, y, lab, anc in pts:
        o += dot(x, y, 5) + text(x + (12 if anc == "start" else -12), y, lab, 9.5, 500, MUTED, anchor=anc)
    o += dot(165, 210, 7, ACCENT) + text(150, 268, "q: “my chain keeps falling off”", 10, 600, ACCENT, anchor="start")
    o += ring(160, 180, 64, ACCENT, dashed=True)
    o += f'<rect x="580" y="30" width="390" height="340" rx="10" fill="#FAFBFC" stroke="{FAINT}"/>'
    o += text(596, 48, "WHERE MEANING SEARCH BLURS", 9, 600, MUTED, anchor="start", spacing="1.2")
    rows = [("part number", "SC-DR-11 ≈ SC-DR-12", WARN), ("negation", "“no fee” ≈ “a fee”", WARN),
            ("rare names", "“Hawthorne” ≈ a street", WARN), ("paraphrase", "“send back” = “return”", OK)]
    for i, (k, v, c) in enumerate(rows):
        y = 100 + i * 66
        o += f'<rect x="600" y="{y-24}" width="350" height="48" rx="6" fill="#fff" stroke="{c}" stroke-width="1.4"/>'
        o += text(616, y, k, 10.5, 600, INK, anchor="start") + text(936, y, v, 10.5, 500, c, anchor="end", family=MONO)
    o += text(775, 352, "red rows: add keyword search and a reranker", 10.5, 600, INK)
    return o + "</svg>"


@fig("fig16-3")
def f16_3():
    W, H = 1000, 420
    o = head(W, H)
    import random
    rng = random.Random(4)
    centers = [(160, 110), (300, 80), (430, 140), (120, 260), (290, 230), (450, 290), (230, 350)]
    for i, (cx, cy) in enumerate(centers):
        near = i in (1, 4)
        if near:
            o += f'<circle cx="{cx}" cy="{cy}" r="62" fill="{ACCENT_BG}" stroke="{ACCENT}" stroke-width="2.2"/>'
        else:
            o += ring(cx, cy, 62, FAINT)
        for _ in range(7):
            a, r = rng.uniform(0, 6.28), rng.uniform(8, 48)
            o += dot(cx + r * math.cos(a), cy + r * math.sin(a), 3.2, ACCENT if near else MUTED)
        o += f'<path d="M{cx-6} {cy} h12 M{cx} {cy-6} v12" stroke="{INK}" stroke-width="1.6"/>'
    o += dot(298, 160, 7, WARN) + text(312, 176, "query", 10.5, 600, WARN, anchor="start")
    o += path([(298, 160), (300, 92)], dashed=True, muted=True) + path([(298, 160), (290, 218)], dashed=True, muted=True)
    o += f'<line x1="540" y1="30" x2="540" y2="350" stroke="{FAINT}"/>'
    o += text(580, 70, "IVF with nprobe = 2", 13, 600, INK, anchor="start")
    o += text(580, 104, "1. compare the query with 7 centers", 11, 500, MUTED, anchor="start")
    o += text(580, 130, "2. scan only the 2 nearest clusters", 11, 500, MUTED, anchor="start")
    o += text(580, 156, "3. exact scores inside them", 11, 500, MUTED, anchor="start")
    o += bars(600, 340, 120, [("1", 0.27), ("2", 0.49), ("4", 0.75), ("8", 1.0)], 1.0, bw=40, gap=36, accent_idx=(1,))
    o += text(760, 392, "nprobe vs recall of exact top 10 (help center, 8 lists)", 9.5, 500, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 17
@fig("fig17-1")
def f17_1():
    W, H = 1000, 400
    o = head(W, H)
    panels = [("Post-filter", "search, then filter", "0.3 of 10", WARN, "fast, starves"),
              ("Pre-filter", "filter, then scan all", "10 of 10", MUTED, "full, slow at scale"),
              ("In-index filter", "filter while searching", "10 of 10", ACCENT, "full and fast")]
    for i, (name, how, res, c, verdict) in enumerate(panels):
        x = 30 + i * 325
        o += f'<rect x="{x}" y="24" width="300" height="350" rx="10" fill="#FAFBFC" stroke="{ACCENT if i == 2 else FAINT}" stroke-width="{2.2 if i == 2 else 1.2}"/>'
        o += text(x + 150, 52, name, 13, 600) + text(x + 150, 78, how, 10.5, 500, MUTED)
        # 20 candidates as dots, 2% visible (blue), rest staff (grey)
        for r in range(4):
            for k in range(10):
                vis = (r * 10 + k) in (7, 23, 31, 38)
                o += dot(x + 33 + k * 26, 110 + r * 24, 6, ACCENT if vis else "#fff", stroke=None if vis else MUTED)
        if i == 0:
            o += f'<rect x="{x+18}" y="96" width="264" height="28" rx="6" fill="none" stroke="{WARN}" stroke-width="1.4" stroke-dasharray="5 4"/>'
            o += text(x + 150, 210, "top 10 by similarity", 10, 500, WARN)
            o += text(x + 150, 230, "then drop what the user can't see", 10, 500, WARN)
        elif i == 1:
            o += path([(x + 150, 196), (x + 150, 226)], muted=True) + text(x + 150, 242, "scan every visible vector", 10, 500, MUTED)
        else:
            o += path([(x + 215, 110), (x + 33 + 3 * 26, 158), (x + 33 + 8 * 26, 182), (x + 33 + 1 * 26, 182)], accent=True)
            o += text(x + 150, 226, "walk the index, count only matches", 10, 500, ACCENT)
        o += f'<rect x="{x+40}" y="270" width="220" height="46" rx="6" fill="#fff" stroke="{c}" stroke-width="1.6"/>'
        o += text(x + 150, 293, res, 15, 700, c, family=MONO)
        o += text(x + 150, 344, verdict, 11, 600, c)
    return o + "</svg>"


@fig("fig17-2")
def f17_2():
    W, H = 1000, 380
    o = head(W, H)
    rows = [("exact float32", 1.0, 76.8), ("IVF nprobe=1", 0.603, 76.8), ("IVF nprobe=4", 0.980, 76.8),
            ("exact int8", 0.957, 19.2), ("binary, rescore x10", 0.556, 2.4)]
    o += text(250, 30, "recall of the true top 10", 11, 600, MUTED) + text(760, 30, "memory for 50,000 × 384", 11, 600, MUTED)
    for i, (lab, rec, mem) in enumerate(rows):
        y = 60 + i * 60
        acc = lab in ("IVF nprobe=4", "exact int8")
        o += text(30, y + 18, lab, 11, 600, INK, anchor="start", family=MONO)
        o += f'<rect x="210" y="{y}" width="{300*rec}" height="36" fill="{ACCENT_BG if acc else GRID}" stroke="{ACCENT if acc else INK}" stroke-width="{2.2 if acc else 1.2}"/>'
        o += text(210 + 300 * rec + 10, y + 18, f"{rec:.2f}", 11, 600, ACCENT if acc else INK, anchor="start", family=MONO)
        o += f'<rect x="640" y="{y}" width="{3.5*mem}" height="36" fill="#fff" stroke="{MUTED}" stroke-width="1.2"/>'
        o += text(640 + 3.5 * mem + 10, y + 18, f"{mem:g} MB", 11, 600, MUTED, anchor="start", family=MONO)
    o += f'<line x1="210" y1="50" x2="210" y2="350" stroke="{INK}" stroke-width="1.4"/><line x1="640" y1="50" x2="640" y2="350" stroke="{INK}" stroke-width="1.4"/>'
    return o + "</svg>"


@fig("fig17-3")
def f17_3():
    W, H = 1000, 330
    o = head(W, H)
    o += node(20, 130, 200, 64, "How many vectors?", accent=True, size=12)
    o += path([(220, 162), (250, 162), (250, 60), (290, 60)]) + tag(250, 100, "&lt; 100k")
    o += path([(220, 162), (290, 162)]) + tag(272, 144, "&lt; 10M", size=9)
    o += path([(220, 162), (250, 162), (250, 264), (290, 264)]) + tag(250, 224, "more")
    o += node(296, 30, 230, 60, "In memory, exact", "NumPy or a flat index")
    o += node(296, 132, 230, 60, "Already run Postgres?", accent=True)
    o += node(296, 234, 230, 60, "Dedicated engine", "sharding, quantization")
    o += path([(526, 162), (590, 162), (590, 90), (640, 90)], accent=True) + tag(590, 120, "yes")
    o += path([(526, 162), (590, 162), (590, 234), (640, 234)]) + tag(590, 204, "no")
    o += node(646, 60, 320, 60, "pgvector + HNSW", "one database, one backup, SQL joins", accent=True)
    o += node(646, 204, 320, 60, "Qdrant, Weaviate, OpenSearch …", "pick on filters and ops, not speed")
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 18
@fig("fig18-1")
def f18_1():
    W, H = 1000, 400
    o = head(W, H)
    o += group(20, 20, 960, 360, "INGESTION · runs every 5 minutes")
    o += f'<g>{doc_glyph(44, 86)}{doc_glyph(52, 80)}{doc_glyph(60, 74)}</g>' + text(76, 140, "docs · HTML", 10, 500, MUTED)
    o += path([(96, 104), (130, 104)])
    o += node(136, 74, 130, 60, "Parse", "to Markdown")
    o += path([(266, 104), (296, 104)])
    o += node(302, 74, 150, 60, "Hash compare", "vs manifest", accent=True)
    o += path([(452, 104), (536, 104)], accent=True) + tag(494, 84, "changed", ACCENT, 9.5)
    o += node(542, 74, 120, 60, "Chunk", "stable ids", accent=True)
    o += path([(662, 104), (690, 104)], accent=True)
    o += node(696, 74, 140, 60, "Embed new", "chunks only", accent=True)
    o += path([(836, 104), (864, 104)], accent=True)
    o += store(870, 62, 96, 84, "Index", "+ ACL")
    o += path([(340, 134), (340, 296)], muted=True) + tag(340, 220, "unchanged", MUTED, 9.5)
    o += node(270, 302, 140, 56, "Skip", "no API call", dashed=True)
    o += path([(420, 134), (420, 250), (560, 250), (560, 296)], muted=True) + tag(490, 250, "missing", MUTED, 9.5)
    o += node(480, 302, 170, 56, "Deleted", "drop its chunks")
    o += path([(650, 330), (918, 330), (918, 152)], muted=True, dashed=True)
    o += node(690, 186, 200, 56, "Freshness check", "edit → searchable &lt; SLA", accent=True)
    return o + "</svg>"


@fig("fig18-2")
def f18_2():
    W, H = 1000, 320
    o = head(W, H)
    o += f'<circle cx="40" cy="150" r="9" fill="{INK}"/>' + path([(49, 150), (94, 150)])
    o += node(100, 120, 140, 60, "New", "embed all")
    o += node(360, 120, 160, 60, "Indexed", "hash stored", accent=True)
    o += node(640, 40, 160, 60, "Changed", "embed diff only", accent=True)
    o += node(640, 200, 160, 60, "Deleted", "drop chunks")
    o += path([(240, 150), (354, 150)], accent=True) + tag(297, 132, "first seen", ACCENT, 9.5)
    o += path([(520, 135), (580, 135), (580, 70), (634, 70)], accent=True) + tag(580, 102, "hash differs", ACCENT, 9.5)
    o += path([(720, 40), (720, 18), (440, 18), (440, 114)], accent=True) + tag(580, 18, "re-indexed", ACCENT, 9.5)
    o += path([(520, 165), (580, 165), (580, 230), (634, 230)]) + tag(580, 198, "gone at source", INK, 9.5)
    o += f'<path d="M420 180 C 400 240, 480 240, 460 186" fill="none" stroke="{MUTED}" stroke-width="1.4" marker-end="url(#am)"/>'
    o += tag(440, 252, "same hash: no-op", MUTED, 9.5)
    o += path([(800, 230), (874, 230)]) + end_state(888, 230)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 20
@fig("fig20-1")
def f20_1():
    W, H = 1000, 490
    o = head(W, H)
    cols = [(30, "WHAT YOU SEE IN THE TRACE"), (410, "UPGRADE"), (630, "RUNS AT"), (730, "EXTRA COST")]
    for x, t in cols:
        o += text(x, 30, t, 9, 600, MUTED, anchor="start", spacing="1.2")
    rows = [("Two questions in one message", "Multi-query", "query", "1 small call"),
            ("Question shares no words with the answer", "HyDE", "query", "1 call"),
            ("Chunk is right but reads out of context", "Contextual chunks", "index", "1 call per chunk, once"),
            ("Answer spread over pages that share a part", "Entity graph", "index", "regex or 1 call per doc"),
            ("Answer lives in a table or diagram image", "Late interaction", "index", "10–100× storage"),
            ("Unknown number of lookups", "Agentic loop", "query", "1–3 calls + searches")]
    for i, (sym, fix, at, cost) in enumerate(rows):
        y = 62 + i * 66
        acc = fix in ("Entity graph", "Multi-query")
        o += f'<rect x="20" y="{y}" width="960" height="54" rx="6" fill="{ACCENT_BG if acc else "#fff"}" stroke="{ACCENT if acc else FAINT}" stroke-width="{2 if acc else 1.2}"/>'
        o += text(36, y + 27, sym, 11, 500, INK, anchor="start")
        o += path([(370, y + 27), (402, y + 27)], accent=acc, muted=not acc)
        o += text(410, y + 27, fix, 11.5, 600, ACCENT if acc else INK, anchor="start")
        o += text(630, y + 27, at, 10.5, 500, MUTED, anchor="start", family=MONO)
        o += text(730, y + 27, cost, 9.5, 500, MUTED, anchor="start")
    o += text(500, 470, "Start from the failing slice of your eval set, never from the technique.", 10.5, 600, INK)
    return o + "</svg>"


@fig("fig20-2")
def f20_2():
    W, H = 1000, 420
    o = head(W, H)
    o += group(20, 20, 600, 380, "ENTITY GRAPH · docs linked by what they mention")
    o += node(34, 180, 200, 56, "“Which bikes use", "SC-BT-625?”", size=12)
    o += path([(234, 208), (250, 208)], accent=True)
    o += f'<rect x="256" y="184" width="120" height="48" rx="24" fill="{ACCENT_BG}" stroke="{ACCENT}" stroke-width="2.2"/>' + text(316, 208, "SC-BT-625", 10.5, 600, ACCENT, family=MONO)
    docs = [(70, "part-sc-bt-625", True), (150, "bike-amp-cargo-625", False), (270, "bike-amp-speed-625", False), (350, "battery-care", True)]
    for y, d, seen in docs:
        linked = d != "battery-care"
        o += path([(376, 208), (420, 208), (420, y), (440, y)], accent=linked, muted=not linked, dashed=not linked, arrow=linked)
        o += f'<rect x="446" y="{y-20}" width="160" height="40" rx="4" fill="#fff" stroke="{INK if linked else FAINT}" stroke-width="1.4"/>'
        o += text(526, y, d, 9, 500, INK if linked else MUTED, family=MONO)
    o += tag(316, 290, "one hop: entity → every doc", ACCENT, 9.5)
    o += tag(526, 382, "no shared entity", MUTED, 9)
    o += text(650, 48, "SET RECALL@10 · 8 MULTI-DOC QUESTIONS", 8.5, 600, MUTED, anchor="start", spacing="1")
    o += bars(690, 320, 200, [("vector + BM25", 0.84), ("+ entity graph", 0.98)], 1.0, bw=70, gap=80, accent_idx=(1,))
    o += text(810, 376, "the graph adds every bike", 9.5, 500, MUTED)
    o += text(810, 398, "that names the part", 9.5, 500, MUTED)
    return o + "</svg>"


@fig("fig20-3")
def f20_3():
    W, H = 1000, 300
    o = head(W, H)
    o += f'<circle cx="40" cy="150" r="9" fill="{INK}"/>' + path([(49, 150), (94, 150)])
    o += node(100, 120, 150, 60, "Search", "query → top 5", accent=True)
    o += node(360, 120, 170, 60, "Judge", "enough? what is missing?", accent=True)
    o += node(680, 30, 200, 60, "Answer", "with sources found")
    o += node(680, 210, 200, 60, "Answer or abstain", "budget spent", dashed=True)
    o += path([(250, 150), (354, 150)], accent=True)
    o += path([(445, 180), (445, 250), (175, 250), (175, 186)], accent=True) + tag(310, 250, "missing: next_query", ACCENT, 9.5)
    o += path([(530, 140), (600, 140), (600, 60), (674, 60)]) + tag(600, 98, "enough", INK, 9.5)
    o += path([(530, 160), (620, 160), (620, 240), (674, 240)], muted=True) + tag(620, 196, "step 3 or bad JSON", MUTED, 9.5)
    o += path([(880, 60), (940, 60), (940, 136)]) + path([(880, 240), (940, 240), (940, 164)], muted=True) + end_state(940, 150)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 21
@fig("fig21-1")
def f21_1():
    W, H = 1000, 380
    o = head(W, H)
    o += node(20, 150, 150, 60, "“warrenty on", "my ebike?”")
    o += path([(170, 180), (200, 180)])
    o += node(206, 150, 130, 60, "Spell fix", "help-center words")
    o += path([(336, 180), (366, 180)])
    o += node(372, 150, 130, 60, "Synonyms", "from search logs")
    o += path([(502, 180), (532, 180)])
    o += node(538, 150, 110, 60, "Route", accent=True)
    o += path([(593, 150), (593, 60), (712, 60)]) + tag(593, 105, "SC-…", INK, 9.5)
    o += path([(648, 180), (712, 180)], accent=True) + tag(680, 164, "rag", ACCENT, 9.5)
    o += path([(593, 210), (593, 300), (712, 300)]) + tag(593, 255, "order", INK, 9.5)
    o += node(718, 30, 260, 60, "Lookup", "exact keyword match, no model")
    o += node(718, 150, 260, 60, "Hybrid + learned ranker", "nDCG@10 on graded judgments", accent=True)
    o += node(718, 270, 260, 60, "Order tool", "guarded SQL, Chapter 22")
    o += text(277, 258, "warranty on my e-bike?", 10, 500, ACCENT, family=MONO)
    o += path([(277, 212), (277, 240)], muted=True, dashed=True, arrow=False)
    o += text(437, 290, "+ e-bike", 10, 500, ACCENT, family=MONO)
    o += path([(437, 212), (437, 272)], muted=True, dashed=True, arrow=False)
    return o + "</svg>"


@fig("fig21-2")
def f21_2():
    W, H = 1000, 380
    o = head(W, H)
    raw = [1.0, 0.35, 0.19, 0.51, 0.09, 0.07, 0.05, 0.04]
    ipw = [0.2, 0.199, 0.2, 0.811, 0.2, 0.205, 0.201, 0.189]
    for k, (title, vals, x0) in enumerate([("RAW CLICKS (share of the top)", raw, 40), ("AFTER INVERSE PROPENSITY WEIGHTING", ipw, 530)]):
        o += text(x0, 30, title, 9, 600, MUTED, anchor="start", spacing="1.2")
        o += f'<line x1="{x0}" y1="300" x2="{x0+430}" y2="300" stroke="{INK}" stroke-width="1.4"/>'
        for i, v in enumerate(vals):
            x = x0 + 10 + i * 52
            acc = (k == 0 and i == 0) or (k == 1 and i == 3)
            truth = i == 3
            bh = 220 * v / max(vals)
            o += f'<rect x="{x}" y="{300-bh}" width="36" height="{bh}" fill="{ACCENT_BG if acc else GRID}" stroke="{ACCENT if acc else INK}" stroke-width="{2.2 if acc else 1.2}"/>'
            o += text(x + 18, 320, str(i + 1), 10, 600 if truth else 500, WARN if truth else MUTED, family=MONO)
        o += text(x0 + 215, 346, "rank shown", 9.5, 500, MUTED)
    o += tag(270, 70, "rank 1 wins on clicks", ACCENT, 9.5)
    o += tag(735, 70, "rank 4 is the best page", ACCENT, 9.5)
    o += text(500, 370, "simulated: best page at rank 4, P(look at rank r) = 1 / r^1.5, 200,000 sessions", 9, 500, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 22
@fig("fig22-1")
def f22_1():
    W, H = 1000, 420
    o = head(W, H)
    o += node(20, 40, 170, 60, "“Revenue by store", "last month?”")
    o += path([(190, 70), (230, 70)])
    o += group(236, 20, 300, 170, "PROMPT · built by the app")
    o += node(252, 48, 268, 36, "Schema + 3 sample values", size=11)
    o += node(252, 92, 268, 36, "Semantic layer: “revenue =”", size=11, accent=True)
    o += node(252, 136, 268, 36, "2 worked examples", size=11)
    o += path([(536, 105), (580, 105)])
    o += node(586, 75, 140, 60, "Model", "writes one SELECT")
    o += path([(726, 105), (790, 105)]) + tag(758, 86, "SQL", MUTED, 9.5)
    o += node(796, 75, 184, 60, "Guard", "Listing 22.1", accent=True)
    o += path([(888, 135), (888, 240)], accent=True) + tag(888, 186, "rows ≤ 200", ACCENT, 9.5)
    o += store(796, 246, 184, 80, "spoke.db", "read-only file", accent=True)
    o += path([(796, 286), (700, 286)])
    o += node(486, 256, 208, 60, "Answer", "numbers + the SQL used")
    o += group(20, 236, 440, 160, "EVAL · execution accuracy")
    o += node(40, 270, 180, 56, "40 questions", "with gold SQL")
    o += path([(220, 298), (254, 298)])
    o += node(260, 270, 180, 56, "Same rows?", "any SQL spelling", accent=True)
    o += text(240, 364, "pass bar 85% before the route goes live", 10, 500, MUTED)
    return o + "</svg>"


@fig("fig22-2")
def f22_2():
    W, H = 1000, 440
    o = head(W, H)
    layers = ["single statement", "SELECT wrapper", "authorizer", "timeout", "row cap"]
    x0, cw = 420, 112
    for j, L in enumerate(layers):
        x = x0 + j * cw
        o += f'<rect x="{x+6}" y="40" width="{cw-12}" height="360" rx="6" fill="#FAFBFC" stroke="{FAINT}"/>'
        o += text(x + cw/2, 26, L, 9, 600, MUTED)
    rows = [("DROP TABLE orders", 1), ("UPDATE products SET price…", 1), ("SELECT 1; DROP TABLE orders", 0),
            ("ATTACH DATABASE …", 1), ("SELECT email FROM customers", 2), ("WITH RECURSIVE … (endless)", 2),
            ("3-way join of order_items", 3), ("SELECT id FROM orders", 4)]
    for i, (sql, stop) in enumerate(rows):
        y = 66 + i * 44
        o += text(30, y, sql, 10, 500, INK, anchor="start", family=MONO)
        o += path([(372, y), (x0 + stop * cw + cw/2 - (44 if stop == 4 else 12), y)], muted=True, arrow=False)
        cx = x0 + stop * cw + cw/2
        if stop == 4:
            o += f'<rect x="{cx-44}" y="{y-13}" width="88" height="26" rx="13" fill="{ACCENT_BG}" stroke="{ACCENT}" stroke-width="1.6"/>' + text(cx, y, "capped", 8.5, 600, ACCENT, family=MONO)
        else:
            o += f'<circle cx="{cx}" cy="{y}" r="11" fill="#fff" stroke="{WARN}" stroke-width="2"/><path d="M{cx-5} {y-5} L{cx+5} {y+5} M{cx+5} {y-5} L{cx-5} {y+5}" stroke="{WARN}" stroke-width="2"/>'
    o += text(500, 426, "Output of spoke-sql attacks: each bad query stops at the first layer that catches it", 9.5, 500, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 23
@fig("fig23-1")
def f23_1():
    W, H = 1000, 490
    o = head(W, H)
    o += group(20, 20, 420, 460, "EVERY REQUEST · assembled in budget")
    blocks = [("System prompt", "fixed", False, 66), ("Recalled facts", "top 3, with dates", True, 66),
              ("Summary", "older turns, ≤ 120 words", True, 66), ("Recent turns", "verbatim", False, 100), ("New message", "", False, 56)]
    y = 50
    for lab, sub, acc, h in blocks:
        o += node(40, y, 260, h - 8, lab, sub or None, accent=acc, size=12)
        y += h
    o += path([(300, 250), (340, 250)], accent=True)
    o += node(346, 220, 80, 60, "Model", size=12)
    o += f'<line x1="40" y1="{y+10}" x2="300" y2="{y+10}" stroke="{INK}" stroke-width="1.2"/>'
    o += text(170, y + 32, "100 turns: 4,607 tokens → 877 sent", 9.5, 600, ACCENT, family=MONO)
    o += group(480, 20, 500, 460, "LONG-TERM MEMORY · per customer")
    o += node(500, 56, 200, 60, "User message", "after each turn")
    o += path([(700, 86), (740, 86)])
    o += node(746, 56, 214, 60, "Extract facts", "small model, JSON", accent=True)
    o += path([(853, 116), (853, 150)])
    o += node(746, 156, 214, 70, "Filters", "secrets · orders · repeats", dashed=True)
    o += path([(853, 226), (853, 262)], accent=True)
    o += store(746, 268, 214, 84, "Facts", "source turn, date, state", accent=True)
    o += path([(746, 310), (700, 310)], muted=True)
    o += node(500, 280, 200, 60, "“What Spoke", "remembers” page")
    o += tag(600, 360, "user sees · edits · deletes", MUTED, 9)
    o += path([(853, 352), (853, 420), (470, 420), (470, 148), (310, 148)], accent=True, dashed=True)
    o += tag(660, 420, "recall by relevance", ACCENT, 9)
    return o + "</svg>"


@fig("fig23-2")
def f23_2():
    W, H = 1000, 330
    o = head(W, H)
    o += f'<circle cx="36" cy="150" r="9" fill="{INK}"/>' + path([(45, 150), (84, 150)])
    o += node(90, 120, 140, 60, "Proposed", "by the extractor")
    o += node(330, 120, 140, 60, "Saved", "visible to user", accent=True)
    o += node(580, 30, 150, 60, "Updated", "same subject", accent=True)
    o += node(580, 210, 150, 60, "Forgotten", "content wiped")
    o += node(90, 240, 140, 56, "Rejected", "secret or order", dashed=True)
    o += path([(230, 150), (324, 150)], accent=True) + tag(277, 132, "kept", ACCENT, 9)
    o += path([(160, 180), (160, 234)], muted=True)
    o += path([(470, 135), (530, 135), (530, 60), (574, 60)], accent=True) + tag(530, 96, "new value", ACCENT, 9)
    o += f'<path d="M700 30 C 720 -4, 760 10, 730 44" fill="none" stroke="{ACCENT}" stroke-width="1.4" marker-end="url(#aa)"/>'
    o += path([(470, 165), (530, 165), (530, 240), (574, 240)]) + tag(530, 204, "user deletes", INK, 9)
    o += path([(730, 60), (780, 60), (780, 220), (736, 220)])
    o += path([(730, 240), (830, 240)]) + end_state(844, 240)
    o += text(655, 290, "summaries reset · audit keeps the event only", 9.5, 500, MUTED)
    o += path([(230, 268), (290, 268)], muted=True) + end_state(304, 268)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 24
@fig("fig24-1")
def f24_1():
    W, H = 1000, 530
    o = head(W, H)
    lanes = [("Browser", 90), ("API", 330), ("Retriever", 530), ("Model", 710), ("Trace store", 900)]
    for name, x in lanes:
        o += node(x - 70, 20, 140, 40, name, size=12, accent=name in ("API",))
        o += f'<line x1="{x}" y1="60" x2="{x}" y2="510" stroke="{FAINT}" stroke-width="1.4" stroke-dasharray="4 4"/>'
    def msg(y, x1, x2, label, acc=False, muted=False, dashed=False):
        mid = (x1 + x2) / 2
        return path([(x1, y), (x2 + (-6 if x2 > x1 else 6), y)], accent=acc, muted=muted, dashed=dashed) + tag(mid, y - 13, label, ACCENT if acc else (MUTED if muted else INK), 9)
    o += msg(90, 90, 330, "POST /api/ask")
    o += msg(124, 330, 530, "search, public only")
    o += msg(152, 530, 330, "5 chunks", muted=True, dashed=True)
    o += msg(186, 330, 90, "event: meta (trace id)", acc=True)
    o += msg(222, 330, 90, "event: sources", acc=True)
    o += msg(256, 330, 710, "stream(prompt)")
    for i, y in enumerate((284, 318, 352)):
        o += path([(710, y), (336, y)], accent=True, muted=False) + path([(330, y + 4), (96, y + 4)], accent=True)
    o += tag(520, 301, "tokens", ACCENT, 9) + tag(210, 304, "event: token × n", ACCENT, 9)
    o += f'<rect x="20" y="374" width="960" height="34" rx="4" fill="none" stroke="{WARN}" stroke-dasharray="5 4"/>'
    o += text(36, 391, "Stop pressed: browser disconnects, API stops reading the model stream", 9.5, 600, WARN, anchor="start")
    o += msg(440, 330, 900, "trace: question, sources, answer, ttft, stopped")
    o += msg(472, 330, 90, "event: done (ttft, total)", acc=True)
    o += msg(504, 90, 900, "POST /api/feedback {trace_id, rating, correction}", muted=True)
    return o + "</svg>"


@fig("fig24-2")
def f24_2():
    W, H = 1000, 470
    o = head(W, H)
    o += f'<image href="ui-spoke.png" x="10" y="10" width="608" height="376"/>'
    o += f'<rect x="10" y="10" width="608" height="376" fill="none" stroke="{FAINT}"/>'
    marks = [(1, 52, 205, "Sources arrive", "before the first word"),
             (2, 520, 205, "Sources the answer did not", "cite are dimmed"),
             (3, 395, 282, "Answer streams in; screen", "readers hear it at pauses"),
             (4, 101, 356, "Thumbs down asks “what", "should it have said?”"),
             (5, 240, 356, "Retry and Edit keep", "the question")]
    for n, x, y, *_ in marks:
        o += badge(x, y, str(n))
    for i, (n, x, y, l1, l2) in enumerate(marks):
        ty = 50 + i * 76
        o += badge(650, ty + 10, str(n)) + text(674, ty, l1, 10, 500, INK, anchor="start") + text(674, ty + 22, l2, 10, 500, INK, anchor="start")
    o += text(314, 420, "spoke-web --demo, offline stand-in model", 9.5, 500, MUTED)
    o += text(314, 444, "every vote is stored against the trace of this answer", 9.5, 500, MUTED)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 25
@fig("fig25-1")
def f25_1():
    W, H = 1000, 380
    o = head(W, H)
    x0, sc = 190, 0.75          # px per ms
    X = lambda ms: x0 + ms * sc
    for ms in range(0, 1001, 200):
        o += f'<line x1="{X(ms)}" y1="50" x2="{X(ms)}" y2="300" stroke="{GRID}" stroke-width="1.2"/>' + text(X(ms), 316, f"{ms}", 9.5, 500, MUTED, family=MONO)
    o += text(X(500), 344, "ms after the caller stops talking", 9.5, 500, MUTED)
    rows = [("Defaults", [("silence", 300, False), ("STT", 100, False), ("model TTFT", 368, True), ("TTS", 131, False)], 887),
            ("Endpoint 200 ms", [("silence", 200, False), ("STT", 100, False), ("model TTFT", 369, True), ("TTS", 131, False)], 787)]
    for i, (name, segs, tot) in enumerate(rows):
        y = 80 + i * 110
        o += text(20, y + 20, name, 11, 600, INK, anchor="start")
        t = 0
        for lab, ms, acc in segs:
            o += f'<rect x="{X(t)}" y="{y}" width="{ms*sc}" height="40" fill="{ACCENT_BG if acc else "#fff"}" stroke="{ACCENT if acc else INK}" stroke-width="{2 if acc else 1.2}"/>'
            o += text(X(t + ms / 2), y + 20, lab, 9.5, 600, ACCENT if acc else INK)
            t += ms
        ok = tot <= 800
        o += text(X(tot) + (8 if not ok else -8), y + 58, f"first audio {tot} ms", 9.5, 600, OK if ok else WARN, anchor="end" if ok else "start")
    o += f'<line x1="{X(800)}" y1="40" x2="{X(800)}" y2="300" stroke="{WARN}" stroke-width="2" stroke-dasharray="6 4"/>'
    o += tag(X(800), 36, "budget 800", WARN, 9.5)
    return o + "</svg>"


@fig("fig25-2")
def f25_2():
    W, H = 1000, 330
    o = head(W, H)
    o += f'<circle cx="36" cy="120" r="9" fill="{INK}"/>' + path([(45, 120), (84, 120)])
    o += node(90, 90, 160, 60, "Listening", "mic open, VAD on", accent=True)
    o += node(410, 90, 160, 60, "Thinking", "STT final, model")
    o += node(730, 90, 160, 60, "Speaking", "audio streaming")
    o += node(410, 240, 160, 60, "Interrupted", "cancel model + TTS")
    o += path([(250, 120), (404, 120)], accent=True) + tag(327, 102, "end of speech", ACCENT, 9)
    o += path([(570, 120), (724, 120)]) + tag(647, 102, "first sentence", INK, 9)
    o += path([(810, 90), (810, 40), (170, 40), (170, 84)]) + tag(490, 40, "finished speaking", INK, 9)
    o += path([(810, 150), (810, 270), (576, 270)], accent=True) + tag(740, 270, "caller talks", ACCENT, 9)
    o += path([(490, 150), (490, 234)], accent=True) + tag(490, 192, "caller talks", ACCENT, 9)
    o += path([(410, 270), (170, 270), (170, 156)], accent=True) + tag(290, 270, "&lt; 50 ms", ACCENT, 9)
    return o + "</svg>"


# ---------------------------------------------------------------- Chapter 26
@fig("fig26-1")
def f26_1():
    W, H = 1000, 420
    o = head(W, H)
    o += node(20, 40, 170, 60, "20 real examples", "from real users")
    o += path([(190, 70), (226, 70)])
    o += node(232, 40, 190, 60, "Prototype", "1 to 2 days, any tool", accent=True)
    o += path([(422, 70), (458, 70)])
    o += node(464, 30, 220, 84, "Measure", "pass rate · cost · p95", accent=True)
    o += text(574, 100, "+ severe failures", 9.5, 400, MUTED)
    o += path([(684, 70), (720, 70)])
    o += node(726, 30, 250, 80, "Ceiling test", "hand-picked perfect context", dashed=True)
    o += path([(851, 110), (851, 160), (500, 160), (500, 184)])
    o += node(400, 190, 200, 60, "decide()", "Listing 26.1", accent=True)
    o += path([(400, 220), (300, 220), (300, 304)], muted=False) + tag(300, 262, "ceiling &lt; bar", INK, 9)
    o += path([(500, 250), (500, 304)]) + tag(500, 278, "a bar missed", INK, 9)
    o += path([(600, 220), (720, 220), (720, 304)], accent=True) + tag(720, 262, "all bars met", ACCENT, 9)
    o += node(200, 310, 200, 64, "STOP", "wrong idea, not wrong prompt")
    o += node(420, 310, 160, 64, "ITERATE", "fix the named reason")
    o += node(620, 310, 200, 64, "BUILD", "port to Part III code", accent=True)
    o += path([(500, 374), (500, 400), (110, 400), (110, 100)], muted=True, dashed=True) + tag(300, 400, "with the reasons as a to-do list", MUTED, 9)
    return o + "</svg>"


@fig("fig26-2")
def f26_2():
    W, H = 1000, 470
    o = head(W, H)
    def ch(x, y, n):
        return tag(x, y, f"Ch {n}", ACCENT, 8.5)
    o += group(20, 20, 170, 430, "CHANNELS")
    o += node(36, 70, 138, 60, "Web UI", "stream · sources") + ch(105, 142, 24)
    o += node(36, 190, 138, 60, "Voice", "800 ms budget") + ch(105, 262, 25)
    o += path([(174, 100), (230, 100), (230, 220), (256, 220)]) + path([(174, 220), (256, 220)])
    o += node(262, 190, 130, 60, "Router", "intent rules", accent=True) + ch(327, 262, 21)
    o += node(262, 330, 130, 60, "Memory", "budget · forget") + ch(327, 402, 23)
    o += path([(300, 250), (300, 324)], muted=True, arrow=True)
    o += path([(392, 205), (430, 205), (430, 90), (470, 90)], accent=True) + tag(430, 150, "rag", ACCENT, 9)
    o += path([(392, 235), (430, 235), (430, 330), (470, 330)]) + tag(430, 285, "orders", INK, 9)
    o += node(476, 60, 200, 60, "RAG + upgrades", "hybrid · rerank · cite", accent=True) + ch(576, 132, "19-20")
    o += node(476, 300, 200, 60, "Text-to-SQL", "guarded, read-only") + ch(576, 372, 22)
    o += path([(676, 90), (730, 90)], accent=True)
    o += store(736, 52, 110, 80, "Index", "+ ACL", accent=True) + ch(791, 146, "16-17")
    o += path([(676, 330), (730, 330)])
    o += store(736, 292, 110, 80, "spoke.db", "read-only")
    o += node(870, 52, 110, 80, "Ingest", "5 min SLA") + path([(870, 92), (852, 92)])
    o += ch(925, 146, 18)
    o += node(560, 196, 280, 60, "Traces + feedback", "every answer, every vote", dashed=True)
    o += path([(676, 120), (700, 120), (700, 190)], muted=True, dashed=True)
    o += path([(840, 226), (900, 226), (900, 400), (720, 400)], muted=True, dashed=True)
    o += node(476, 410 - 30, 240, 44, "Capstone report card", size=11, accent=True) + ch(596, 440, 26)
    return o + "</svg>"


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:]
    for name, f in FIGS.items():
        if not only or any(name.startswith(p) for p in only):
            svg = f()
            import xml.etree.ElementTree as ET
            ET.fromstring(svg)                      # fail fast on unescaped < or &
            (OUT / f"{name}.svg").write_text(svg)
    print(len(FIGS), "figures")
