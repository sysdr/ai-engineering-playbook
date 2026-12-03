import sys, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from svgkit import *

def doc_icon(x, y, s=1.0, color="green", seed=3):
    f, st, t = PAL[color]
    o = ""
    for i, dx in enumerate((10, 5, 0)):
        o += f'<path d="{blob_rect(x+dx*s, y-dx*s, 46*s, 58*s, 7, seed+i, 1.2)}" fill="#fff" stroke="{st}" stroke-width="2" filter="url(#sh)"/>'
    for k in range(4):
        o += f'<path d="M{x+9*s} {y+(14+k*10)*s} q{14*s} {-2*s} {28*s} 0" stroke="{st}" stroke-width="2" fill="none" stroke-linecap="round" opacity=".7"/>'
    return o

def cylinder(cx, y, w, h, color, label):
    f, s, t = PAL[color]
    rx, ry = w/2, 13
    return (f'<g filter="url(#sh)"><path d="M{cx-rx} {y} C{cx-rx} {y+h+ry*0.3} {cx-rx} {y+h} {cx-rx} {y+h} '
            f'A{rx} {ry} 0 0 0 {cx+rx} {y+h} L{cx+rx} {y} A{rx} {ry} 0 0 0 {cx-rx} {y} Z" fill="{f}" stroke="{s}" stroke-width="2.4"/>'
            f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="{ry}" fill="#fff" stroke="{s}" stroke-width="2.4"/>'
            f'<path d="M{cx-rx} {y+h*0.45} A{rx} {ry} 0 0 0 {cx+rx} {y+h*0.45}" fill="none" stroke="{s}" stroke-width="1.6" opacity=".6"/></g>'
            f'<text x="{cx}" y="{y+h*0.72}" text-anchor="middle" dominant-baseline="middle" font-size="19" font-weight="600" fill="{t}" filter="url(#tsh)">{label}</text>')

def bubble(cx, cy, r, color, seed=5):
    f, s, t = PAL[color]
    o = f'<path d="{blob_circle(cx, cy, r, seed)}" fill="{f}" stroke="{s}" stroke-width="2.4" filter="url(#sh)"/>'
    o += f'<path d="M{cx-r*0.55} {cy+r*0.75} q{-6} {16} {-16} {20} q{14} 0 {26} {-12}" fill="{f}" stroke="{s}" stroke-width="2.4" stroke-linejoin="round"/>'
    for dx in (-0.38, 0, 0.38):
        o += f'<circle cx="{cx+dx*r}" cy="{cy}" r="{r*0.09}" fill="{s}"/>'
    return o

def mini_chunks(x, y, color, n=3, seed=9):
    f, s, t = PAL[color]
    return "".join(f'<path d="{blob_rect(x, y+i*16, 58, 11, 5, seed+i, 1)}" fill="{f}" stroke="{s}" stroke-width="2" filter="url(#sh)"/>' for i in range(n))

def faded_icon(cx, cy, kind, seed):
    f, s, t = PAL["grey"]
    o = f'<path d="{blob_circle(cx, cy, 27, seed)}" fill="{f}" stroke="{s}" stroke-width="2" stroke-dasharray="5 4" filter="url(#sh)"/>'
    if kind == "gauge":
        o += f'<path d="M{cx-14} {cy+6} A14 14 0 0 1 {cx+14} {cy+6}" fill="none" stroke="{s}" stroke-width="3" stroke-linecap="round"/><path d="M{cx} {cy+6} L{cx+8} {cy-6}" stroke="{s}" stroke-width="3" stroke-linecap="round"/>'
    if kind == "screen":
        o += f'<rect x="{cx-15}" y="{cy-11}" width="30" height="20" rx="3" fill="none" stroke="{s}" stroke-width="3"/><path d="M{cx-7} {cy+15} h14" stroke="{s}" stroke-width="3" stroke-linecap="round"/>'
    if kind == "gear":
        o += f'<circle cx="{cx}" cy="{cy}" r="9" fill="none" stroke="{s}" stroke-width="3"/>' + "".join(
            f'<path d="M{cx+12*__import__("math").cos(a):.1f} {cy+12*__import__("math").sin(a):.1f} L{cx+17*__import__("math").cos(a):.1f} {cy+17*__import__("math").sin(a):.1f}" stroke="{s}" stroke-width="3.4" stroke-linecap="round"/>'
            for a in [i*0.785 for i in range(8)])
    return o

# ---------- Figure 17.1: RAG inside Spoke ----------
def fig1():
    W, H = 980, 470
    o = head(W, H)
    o += f'<path d="{blob_rect(20, 20, 940, 430, 30, 2, 3)}" fill="none" stroke="#CBD5E1" stroke-width="2.4" stroke-dasharray="9 7"/>'
    # ingest lane (green)
    o += f'<path d="{blob_rect(50, 52, 560, 150, 24, 4, 2)}" fill="#F3FBF6" stroke="none"/>'
    o += doc_icon(85, 95)
    o += box(70, 165, 110, 30, "green", "Help docs", seed=11, size=15)
    o += arrow(160, 120, 268, 120, bend=-10, color="#22A06B")
    o += mini_chunks(275, 98, "green")
    o += arrow(345, 120, 440, 120, bend=-10, color="#22A06B")
    o += cylinder(510, 85, 120, 86, "blue", "Index")
    # query lane (blue)
    o += f'<path d="{blob_rect(50, 262, 880, 160, 24, 6, 2)}" fill="#F2F7FE" stroke="none"/>'
    o += bubble(115, 330, 40, "blue")
    o += box(68, 385, 96, 28, "blue", "Question", seed=13, size=15)
    # retrieval: today's concept (orange)
    o += f'<path d="{blob_circle(510, 330, 46, 21)}" fill="#FFF1E3" stroke="#F08A24" stroke-width="3" filter="url(#sh)"/>'
    o += f'<circle cx="503" cy="323" r="15" fill="none" stroke="#F08A24" stroke-width="4"/><path d="M514 334 l14 14" stroke="#F08A24" stroke-width="5" stroke-linecap="round"/>'
    o += arrow(160, 330, 458, 330, bend=-8, hot=True, width=3)
    o += arrow(510, 182, 510, 280, bend=0, hot=True, width=3)
    o += box(610, 300, 110, 60, "blue", "LLM", seed=17, size=21)
    o += arrow(558, 330, 604, 330, hot=True, width=3)
    o += box(762, 288, 162, 84, "orange", "Answer + sources", seed=19, size=16)
    o += arrow(722, 330, 764, 330, hot=True, width=3)
    # the rest of Spoke, faded: evals, UI, agent tools (later chapters)
    for cx, k, sd in ((700, "gauge", 31), (790, "screen", 33), (880, "gear", 35)):
        o += faded_icon(cx, 120, k, sd)
    o += arrow(845, 286, 790, 160, bend=-20, color="#9AA5B1", dash=True, width=2)
    return o + "</svg>"

# ---------- Figure 17.2: fixed-size vs structure-aware chunks ----------
def page(x, y, mode):
    o = f'<path d="{blob_rect(x, y, 300, 330, 16, 41 if mode=="bad" else 43, 1.6)}" fill="#fff" stroke="#94A3B8" stroke-width="2.2" filter="url(#sh)"/>'
    def heading(yy): return f'<path d="M{x+24} {yy} q70 -3 130 0" stroke="#1E3A8A" stroke-width="7" stroke-linecap="round" fill="none"/>'
    def lines(yy, n):
        return "".join(f'<path d="M{x+24} {yy+i*15} q120 -2 {230 if i<n-1 else 150} 0" stroke="#CBD5E1" stroke-width="4" stroke-linecap="round" fill="none"/>' for i in range(n))
    def table(yy):
        t = f'<rect x="{x+24}" y="{yy}" width="252" height="74" rx="6" fill="#E7F7EE" stroke="#22A06B" stroke-width="2"/>'
        for r in (1, 2, 3): t += f'<path d="M{x+24} {yy+r*18.5} h252" stroke="#22A06B" stroke-width="1.4"/>'
        t += f'<path d="M{x+130} {yy} v74" stroke="#22A06B" stroke-width="1.4"/>'
        return t
    body = heading(y+30) + lines(y+52, 3) + table(y+110) + heading(y+218) + lines(y+240, 4)
    if mode == "good":
        bands = [(y+14, 82, "blue", 51), (y+100, 96, "green", 53), (y+202, 112, "orange", 55)]
        for yy, hh, c, sd in bands:
            f, s, _ = PAL[c]
            o += f'<path d="{blob_rect(x+12, yy, 276, hh, 12, sd, 1.4)}" fill="{f}" stroke="{s}" stroke-width="2.2" opacity=".95"/>'
        o += body
    else:
        o += body
        for yy in (y+84, y+150, y+232):
            o += f'<path d="M{x-6} {yy} q80 4 156 0 t156 0" stroke="#F08A24" stroke-width="3" stroke-dasharray="9 6" fill="none"/>'
            o += f'<g transform="translate({x-18},{yy})"><circle r="9" fill="#FFF1E3" stroke="#F08A24" stroke-width="2"/><path d="M-4 -4 L4 4 M4 -4 L-4 4" stroke="#F08A24" stroke-width="2.4" stroke-linecap="round"/></g>'
    return o

def fig2():
    W, H = 820, 470
    o = head(W, H)
    o += page(70, 40, "bad") + page(450, 40, "good")
    # verdict badges
    o += f'<g filter="url(#sh)"><path d="{blob_circle(220, 160+40, 0.01, 1)}" fill="none"/></g>'
    o += box(120, 395, 200, 46, "orange", "Fixed size", seed=61, size=19)
    o += box(500, 395, 200, 46, "green", "Structure-aware", seed=63, size=19)
    # cross / check
    o += f'<g transform="translate(345,395)" filter="url(#sh)"><path d="{blob_circle(0,23,19,71)}" fill="#FFF1E3" stroke="#F08A24" stroke-width="2.4"/><path d="M-7 16 L7 30 M7 16 L-7 30" stroke="#C2410C" stroke-width="3.4" stroke-linecap="round"/></g>'
    o += f'<g transform="translate(725,395)" filter="url(#sh)"><path d="{blob_circle(0,23,19,73)}" fill="#E7F7EE" stroke="#22A06B" stroke-width="2.4"/><path d="M-8 23 L-2 30 L9 15" fill="none" stroke="#15803D" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return o + "</svg>"

# ---------- Figure 17.3: hybrid retrieval ----------
def ranked(x, y, color, order, seed):
    f, s, t = PAL[color]
    o = ""
    for i, w in enumerate(order):
        o += f'<path d="{blob_rect(x, y+i*17, w, 11, 5, seed+i, 0.8)}" fill="{f}" stroke="{s}" stroke-width="1.8"/>'
    return o

def fig3():
    W, H = 1000, 380
    o = head(W, H)
    o += bubble(80, 190, 44, "blue", seed=81)
    o += box(220, 60, 170, 70, "blue", "Keywords", seed=83, size=20)
    o += box(220, 250, 170, 70, "green", "Meaning", seed=85, size=20)
    o += arrow(126, 172, 214, 104, bend=-14)
    o += arrow(126, 210, 214, 280, bend=14)
    o += ranked(410, 72, "blue", [70, 58, 46, 36], 87)
    o += ranked(410, 262, "green", [70, 58, 46, 36], 91)
    o += arrow(490, 100, 568, 172, bend=10)
    o += arrow(490, 292, 568, 212, bend=-10)
    o += circle(620, 192, 52, "orange", "Fuse", seed=95, size=21)
    o += arrow(674, 192, 712, 192, hot=True, width=3)
    o += box(718, 152, 130, 80, "orange", "Rerank", seed=97, size=20)
    o += arrow(850, 192, 878, 192, hot=True, width=3)
    # top 5 stack
    o += f'<g filter="url(#sh)">' + "".join(
        f'<path d="{blob_rect(884, 132+i*20, 84, 14, 6, 101+i, 0.8)}" fill="#FFF1E3" stroke="#F08A24" stroke-width="2"/>' for i in range(5)) + "</g>"
    o += f'<text x="926" y="258" text-anchor="middle" dominant-baseline="middle" font-size="19" font-weight="700" fill="#7C3A06" filter="url(#tsh)">Top 5</text>'
    return o + "</svg>"

# ---------- Figure 17.4: answer state machine ----------
def diamond(cx, cy, w, h, color, label, seed):
    f, s, t = PAL[color]
    import random; r = random.Random(seed)
    j = lambda: r.uniform(-1.5, 1.5)
    d = (f"M{cx+j()} {cy-h/2} Q{cx+w*0.3} {cy-h*0.22+j()} {cx+w/2} {cy+j()} "
         f"Q{cx+w*0.3} {cy+h*0.22+j()} {cx+j()} {cy+h/2} Q{cx-w*0.3} {cy+h*0.22+j()} {cx-w/2} {cy+j()} "
         f"Q{cx-w*0.3} {cy-h*0.22+j()} {cx+j()} {cy-h/2} Z")
    return (f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="2.4" stroke-linejoin="round" filter="url(#sh)"/>'
            f'<text x="{cx}" y="{cy}" text-anchor="middle" dominant-baseline="middle" font-size="18" font-weight="600" fill="{t}" filter="url(#tsh)">{label}</text>')

def fig4():
    W, H = 940, 360
    o = head(W, H)
    o += bubble(70, 180, 38, "blue", seed=111)
    o += box(150, 145, 150, 70, "blue", "Retrieve", seed=113, size=20)
    o += arrow(112, 180, 144, 180)
    o += diamond(450, 180, 220, 130, "orange", "Evidence?", 115)
    o += arrow(302, 180, 336, 180)
    o += box(650, 50, 230, 74, "green", "Cite and answer", seed=117, size=19)
    o += box(650, 236, 230, 74, "orange", "Say “I don’t know”", seed=119, size=18)
    o += arrow(530, 140, 644, 92, bend=-16, color="#22A06B")
    o += arrow(530, 220, 644, 270, bend=16, hot=True)
    # check and dash icons on the branches
    o += f'<g transform="translate(588,96)"><circle r="12" fill="#E7F7EE" stroke="#22A06B" stroke-width="2" filter="url(#sh)"/><path d="M-5 0 L-1 4 L6 -4" fill="none" stroke="#15803D" stroke-width="2.6" stroke-linecap="round"/></g>'
    o += f'<g transform="translate(588,266)"><circle r="12" fill="#FFF1E3" stroke="#F08A24" stroke-width="2" filter="url(#sh)"/><path d="M-5 0 h10" stroke="#C2410C" stroke-width="2.6" stroke-linecap="round"/></g>'
    # loop back: no evidence -> rewrite query and retrieve once more
    o += arrow(450, 116, 230, 140, bend=40, dash=True, color="#94A3B8")
    return o + "</svg>"

if __name__ == "__main__":
    for n, f in (("17-1", fig1), ("17-2", fig2), ("17-3", fig3), ("17-4", fig4)):
        open(HERE / f"fig{n}.svg", "w").write(f())
    print("done")
