import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from linekit import *

def doc_glyph(x, y, w=26, h=32, c=INK):
    f = 8
    o = f'<path d="M{x} {y} L{x+w-f} {y} L{x+w} {y+f} L{x+w} {y+h} L{x} {y+h} Z M{x+w-f} {y} L{x+w-f} {y+f} L{x+w} {y+f}" fill="#fff" stroke="{c}" stroke-width="1.3" stroke-linejoin="round"/>'
    for k in range(3):
        o += f'<line x1="{x+5}" y1="{y+13+k*6}" x2="{x+w-5}" y2="{y+13+k*6}" stroke="{FAINT}" stroke-width="1.3"/>'
    return o

# Figure 1: architecture
def fig_arch():
    W, H = 1040, 520
    o = head(W, H)
    o += group(20, 20, 1000, 170, "OFFLINE · INGESTION (runs on every docs change)")
    y = 80; h = 64
    o += f'<g>{doc_glyph(52, 88)}{doc_glyph(60, 82)}{doc_glyph(68, 76)}</g>' + text(80, 166, "Help centre", 11, 500, MUTED)
    xs = [(140, "Parse", "Markdown, PDF"), (300, "Chunk", "by structure"), (460, "Embed", "+ heading path")]
    o += path([(104, 112), (134, 112)])
    for i, (x, l, s) in enumerate(xs):
        o += node(x, y, 130, h, l, s, accent=(l != "Parse"))
        if i < len(xs) - 1:
            o += path([(x + 130, 112), (x + 160 - 6, 112)], accent=True)
    o += path([(590, 112), (646, 112)], accent=True)
    o += store(652, 66, 150, 92, "Index", "vectors · BM25 · ACL", accent=True)
    o += node(850, 80, 150, 64, "Change feed", "hash per chunk", dashed=True)
    o += path([(850, 112), (808, 112)], muted=True, dashed=True)
    o += badge(316, 80, "1") + badge(476, 80, "2")
    # online
    o += group(20, 220, 1000, 280, "ONLINE · QUERY PATH (p95 budget 2.5 s)")
    oy = 290
    o += node(40, oy, 110, 60, "Client")
    o += node(185, oy, 120, 60, "API", "auth · tenant")
    o += node(340, oy, 130, 60, "Retrieve", "hybrid, top 50", accent=True)
    o += node(505, oy, 130, 60, "Rerank", "top 5", accent=True)
    o += node(670, oy, 130, 60, "Generate", "cited answer", accent=True)
    o += node(835, oy, 160, 60, "Verify", "citations · policy", accent=True)
    o += path([(150, oy+30), (179, oy+30)])
    o += path([(305, oy+30), (334, oy+30)])
    for x in (470, 635, 800):
        o += path([(x, oy+30), (x+29, oy+30)], accent=True)
    o += path([(915, oy+60), (915, 400), (95, 400), (95, oy+66)])
    o += tag(505, 400, "streamed response with sources")
    o += path([(405, oy), (405, 250), (727, 250), (727, 164)], accent=True)
    o += tag(560, 250, "filter by user ACL inside the query", ACCENT)
    o += badge(356, oy, "3") + badge(521, oy, "4") + badge(686, oy, "5") + badge(851, oy, "6")
    # observe
    o += node(340, 430, 300, 48, "Traces + eval harness", "every request: chunk ids, scores, tokens, latency", fill="#FFFFFF", dashed=True, size=12)
    o += path([(405, 350), (405, 424)], muted=True, dashed=True)
    o += path([(752, 350), (752, 455), (646, 455)], muted=True, dashed=True)
    return o + "</svg>"

# Figure 2: failure map
def fig_fail():
    W, H = 1040, 300
    o = head(W, H)
    stages = ["Content", "Parse", "Chunk", "Retrieve", "Rank", "Assemble", "Generate"]
    fails = [("F1", "not in corpus"), ("F2", "text lost in parsing"), ("F3", "fact split across chunks"),
             ("F4", "right chunk not in top 50"), ("F5", "right chunk below top 5"),
             ("F6", "lost in a long context"), ("F7", "unsupported claim")]
    x0, w, gap, y = 30, 120, 25, 150
    for i, s in enumerate(stages):
        x = x0 + i * (w + gap)
        o += node(x, y, w, 52, s, accent=(s in ("Chunk", "Retrieve", "Rank", "Generate")))
        if i < len(stages) - 1:
            o += path([(x + w, y + 26), (x + w + gap - 5, y + 26)])
        cx = x + w / 2
        o += f'<line x1="{cx}" y1="{y}" x2="{cx}" y2="{y-36}" stroke="{WARN}" stroke-width="1.2" stroke-dasharray="3 3"/>'
        o += badge(cx, y - 46, fails[i][0], WARN, 13)
        o += text(cx, y - 80 if i % 2 == 0 else y - 112, fails[i][1], 10.5, 500, INK)
        if i % 2 == 1:
            o += f'<line x1="{cx}" y1="{y-100}" x2="{cx}" y2="{y-60}" stroke="{FAINT}" stroke-width="1"/>'
    # measurement bands
    o += f'<path d="M{x0+2*(w+gap)} 228 v8 h{3*(w+gap)-gap} v-8" fill="none" stroke="{ACCENT}" stroke-width="1.4"/>'
    o += text(x0 + 2*(w+gap) + (3*(w+gap)-gap)/2, 252, "recall@k · MRR · nDCG", 11.5, 600, ACCENT, family=MONO)
    o += f'<path d="M{x0+5*(w+gap)} 228 v8 h{2*(w+gap)-gap} v-8" fill="none" stroke="{OK}" stroke-width="1.4"/>'
    o += text(x0 + 5*(w+gap) + (2*(w+gap)-gap)/2, 252, "faithfulness · citations", 11.5, 600, OK, family=MONO)
    o += f'<path d="M{x0} 228 v8 h{2*(w+gap)-gap} v-8" fill="none" stroke="{MUTED}" stroke-width="1.4"/>'
    o += text(x0 + (2*(w+gap)-gap)/2, 252, "no-answer · parse checks", 11.5, 600, MUTED, family=MONO)
    return o + "</svg>"

# Figure 3: chunking
def page_lines(x, y, mode):
    o = f'<rect x="{x}" y="{y}" width="280" height="330" rx="4" fill="#fff" stroke="{INK}" stroke-width="1.4"/>'
    def head_l(yy): return f'<line x1="{x+22}" y1="{yy}" x2="{x+140}" y2="{yy}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    def body(yy, n): return "".join(f'<line x1="{x+22}" y1="{yy+i*14}" x2="{x+(250 if i<n-1 else 170)}" y2="{yy+i*14}" stroke="{FAINT}" stroke-width="3" stroke-linecap="round"/>' for i in range(n))
    def table(yy):
        t = f'<rect x="{x+22}" y="{yy}" width="236" height="72" fill="#fff" stroke="{MUTED}" stroke-width="1.2"/>'
        t += f'<rect x="{x+22}" y="{yy}" width="236" height="18" fill="{GRID}" stroke="{MUTED}" stroke-width="1.2"/>'
        for r in (36, 54): t += f'<line x1="{x+22}" y1="{yy+r}" x2="{x+258}" y2="{yy+r}" stroke="{MUTED}" stroke-width="1"/>'
        t += f'<line x1="{x+120}" y1="{yy}" x2="{x+120}" y2="{yy+72}" stroke="{MUTED}" stroke-width="1"/>'
        return t
    o += head_l(y+28) + body(y+48, 3) + table(y+100) + head_l(y+206) + body(y+226, 5)
    if mode == "fixed":
        for yy in (y+80, y+146, y+262):
            o += f'<line x1="{x-14}" y1="{yy}" x2="{x+294}" y2="{yy}" stroke="{WARN}" stroke-width="1.4" stroke-dasharray="6 4"/>'
        o += f'<g transform="translate({x+300},{y+146})"><circle r="9" fill="#fff" stroke="{WARN}" stroke-width="1.4"/><path d="M-4 -4 L4 4 M4 -4 L-4 4" stroke="{WARN}" stroke-width="1.6"/></g>'
    else:
        for i, (y1, y2) in enumerate(((y+14, y+82), (y+94, y+180), (y+192, y+306))):
            bx = x + 292
            o += f'<path d="M{bx} {y1} h8 v{y2-y1} h-8" fill="none" stroke="{ACCENT}" stroke-width="1.6"/>'
            o += tag(bx + 30, (y1+y2)/2, f"C{i+1}", ACCENT, 11, bg=False)
    return o

def fig_chunk():
    W, H = 860, 420
    o = head(W, H)
    o += page_lines(60, 30, "fixed") + page_lines(480, 30, "struct")
    o += text(200, 396, "Fixed size", 13, 600, INK)
    o += text(620, 396, "Structure-aware", 13, 600, INK)
    o += tag(200, 186, "table split", WARN)
    return o + "</svg>"

# Figure 4: sequence diagram
def fig_seq():
    W, H = 1040, 620
    o = head(W, H)
    lanes = [("API", 90), ("Keyword index", 270), ("Vector index", 450), ("Reranker", 630), ("LLM", 820)]
    for name, x in lanes:
        o += node(x - 70, 20, 140, 40, name, accent=name == "Reranker", size=12.5)
        o += f'<line x1="{x}" y1="60" x2="{x}" y2="600" stroke="{FAINT}" stroke-width="1.4" stroke-dasharray="4 4"/>'
    def bar(x, y1, y2, acc=False):
        return f'<rect x="{x-6}" y="{y1}" width="12" height="{y2-y1}" fill="{ACCENT_BG if acc else GRID}" stroke="{ACCENT if acc else INK}" stroke-width="1"/>'
    def msg(x1, x2, y, label, accent=False, ret=False, lx=None):
        s = path([(x1, y), (x2 + (-6 if x2 > x1 else 6), y)], accent=accent, muted=ret, dashed=ret)
        return s + tag(lx or (x1 + x2)/2, y - 13, label, MUTED if ret else (ACCENT if accent else INK), 11)
    o += bar(90, 80, 580) + bar(270, 120, 214) + bar(450, 156, 244) + bar(630, 340, 400, True) + bar(820, 460, 570)
    o += f'<rect x="56" y="92" width="452" height="170" fill="none" stroke="{MUTED}" stroke-width="1.2"/>'
    o += f'<path d="M56 92 h44 v14 l-8 8 h-36 z" fill="#fff" stroke="{MUTED}" stroke-width="1.2"/>' + text(76, 103, "par", 10.5, 600, MUTED, family=MONO)
    o += msg(96, 264, 132, "bm25(q, k=50)", lx=180)
    o += msg(96, 444, 170, "knn(embed(q), k=50, acl)", lx=360)
    o += msg(264, 96, 208, "50 ids", ret=True, lx=180)
    o += msg(444, 96, 240, "50 ids", ret=True, lx=360)
    o += f'<path d="M96 282 h40 v22 h-34" fill="none" stroke="{INK}" stroke-width="1.4" marker-end="url(#a)"/>' + text(150, 293, "fuse: rrf(k=60)", 11, 500, INK, anchor="start", family=MONO)
    o += msg(96, 624, 346, "rerank(q, 50 chunks)", accent=True)
    o += msg(624, 96, 394, "top 5 + scores", ret=True)
    o += f'<path d="M96 414 h40 v22 h-34" fill="none" stroke="{INK}" stroke-width="1.4" marker-end="url(#a)"/>' + text(150, 425, "build context (best first)", 11, 500, INK, anchor="start", family=MONO)
    o += msg(96, 814, 466, "generate(system, 5 sources, q)")
    o += msg(814, 96, 516, "token stream", ret=True)
    o += msg(814, 96, 564, "usage, stop_reason", ret=True)
    def br(y1, y2, label):
        return (f'<path d="M900 {y1} h8 v{y2-y1} h-8" fill="none" stroke="{MUTED}" stroke-width="1.2"/>'
                + text(918, (y1+y2)/2, label, 11, 600, MUTED, anchor="start", family=MONO))
    o += br(110, 250, "retrieval") + br(334, 402, "rerank") + br(452, 572, "generation")
    return o + "</svg>"

# Figure 5: state machine
def fig_state():
    W, H = 1000, 380
    o = head(W, H)
    o += f'<circle cx="40" cy="170" r="9" fill="{INK}"/>' + path([(49, 170), (84, 170)])
    st = {"Retrieve": (90, 140), "Assess": (290, 140), "Rewrite": (290, 280), "Answer": (520, 60),
          "Abstain": (520, 230), "Verify": (740, 60)}
    for k, (x, y) in st.items():
        o += node(x, y, 140, 60, k, accent=k in ("Assess", "Verify"))
    o += path([(230, 170), (284, 170)])
    o += path([(430, 155), (470, 155), (470, 90), (514, 90)], accent=True) + tag(470, 122, "strong", ACCENT)
    o += path([(430, 185), (470, 185), (470, 260), (514, 260)]) + tag(470, 222, "none", MUTED)
    o += path([(360, 200), (360, 274)]) + tag(360, 238, "weak, 1st try")
    o += path([(290, 310), (160, 310), (160, 206)]) + tag(222, 310, "rewritten q")
    o += path([(660, 90), (734, 90)], accent=True)
    o += path([(810, 120), (810, 260), (666, 260)], muted=True, dashed=True) + tag(810, 190, "citation fails", MUTED)
    # end state
    o += path([(880, 90), (934, 90)]) + f'<circle cx="948" cy="90" r="11" fill="#fff" stroke="{INK}" stroke-width="1.4"/><circle cx="948" cy="90" r="6" fill="{INK}"/>'
    o += path([(590, 290), (590, 340), (948, 340), (948, 107)])
    o += tag(770, 340, "NO_ANSWER + log gap")
    return o + "</svg>"

# Cover: isometric stack of seven levels in line art
def fig_cover():
    import math
    W, H = 900, 820
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">'
    cx, base = 450, 650
    dx, dy = 250, 125
    cols = ["#64748B", "#2563EB", "#0EA5A5", "#7C5CFF", "#E8590C", "#F59F00", "#E9EEF5"]
    for i in range(7):
        y = base - i * 74
        pts = [(cx, y - dy), (cx + dx, y), (cx, y + dy), (cx - dx, y)]
        d = "M" + " L".join(f"{a} {b}" for a, b in pts) + " Z"
        side = f'M{cx-dx} {y} L{cx-dx} {y+14} L{cx} {y+dy+14} L{cx+dx} {y+14} L{cx+dx} {y} L{cx} {y+dy} Z'
        o += f'<path d="{side}" fill="#0B1220" stroke="{cols[i]}" stroke-width="1.3" opacity="0.95"/>'
        o += f'<path d="{d}" fill="#0B1220" stroke="{cols[i]}" stroke-width="1.6"/>'
        # inner grid lines
        for k in (1, 2, 3):
            t = k / 4
            o += f'<line x1="{cx-dx*(1-t)}" y1="{y-dy*t}" x2="{cx+dx*t}" y2="{y+dy*(1-t)}" stroke="{cols[i]}" stroke-width="0.6" opacity="0.35"/>'
        o += f'<text x="{cx+dx+18}" y="{y+6}" font-size="15" font-weight="600" fill="{cols[i]}" font-family="{MONO}">L{i}</text>'
    # nodes on top plate
    y = base - 6 * 74
    for (px, py) in [(-90, 0), (0, -45), (90, 0), (0, 45)]:
        o += f'<circle cx="{cx+px}" cy="{y+py}" r="9" fill="#0B1220" stroke="#fff" stroke-width="1.6"/>'
    o += f'<path d="M{cx-90} {y} L{cx} {y-45} L{cx+90} {y} L{cx} {y+45} Z M{cx-90} {y} L{cx+90} {y}" fill="none" stroke="#fff" stroke-width="1" opacity=".7"/>'
    return o + "</svg>"

def fig_part():
    W, H = 760, 150
    o = head(W, H).replace(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>', "")
    o += doc_glyph(20, 54) + path([(56, 70), (100, 70)])
    o += node(106, 44, 110, 52, "Chunk", accent=True) + path([(216, 70), (260, 70)], accent=True)
    o += store(266, 30, 120, 80, "Index", accent=True) + path([(386, 70), (430, 70)], accent=True)
    o += node(436, 44, 110, 52, "Retrieve", accent=True) + path([(546, 70), (590, 70)], accent=True)
    o += node(596, 44, 140, 52, "Cited answer", accent=True)
    return o + "</svg>"

if __name__ == "__main__":
    out = HERE
    for name, f in [("fig-arch", fig_arch), ("fig-fail", fig_fail), ("fig-chunk", fig_chunk), ("fig-seq", fig_seq),
                    ("fig-state", fig_state), ("cover", fig_cover), ("part3", fig_part)]:
        (out / f"{name}.svg").write_text(f())
    print("ok")
