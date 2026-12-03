"""Tiny kit for hand-drawn style SVG figures: wobbly shapes, soft shadows, centred text."""
import math, random

PAL = {
 "blue":   ("#E8F1FD", "#3B82F6", "#1E3A8A"),   # fill, stroke, text
 "green":  ("#E7F7EE", "#22A06B", "#14532D"),
 "orange": ("#FFF1E3", "#F08A24", "#7C3A06"),
 "grey":   ("#F4F6F8", "#9AA5B1", "#334155"),
}

def head(w, h):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
 <filter id="sh" x="-20%" y="-20%" width="140%" height="150%">
  <feDropShadow dx="2" dy="4" stdDeviation="4" flood-color="#0F172A" flood-opacity="0.16"/>
 </filter>
 <filter id="tsh" x="-10%" y="-30%" width="120%" height="160%">
  <feDropShadow dx="0" dy="1" stdDeviation="0.6" flood-color="#0F172A" flood-opacity="0.18"/>
 </filter>
 <marker id="ah" viewBox="0 0 12 12" refX="9" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
  <path d="M1.5 1.8 Q6 5 10.5 6 Q6 7 1.5 10.2 Q3.5 6 1.5 1.8Z" fill="#475569"/>
 </marker>
 <marker id="aho" viewBox="0 0 12 12" refX="9" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
  <path d="M1.5 1.8 Q6 5 10.5 6 Q6 7 1.5 10.2 Q3.5 6 1.5 1.8Z" fill="#F08A24"/>
 </marker>
</defs>
<rect width="{w}" height="{h}" fill="#FFFFFF"/>
<style>text{{font-family:Inter,sans-serif;}}</style>
'''

def _j(r, a):
    return r.uniform(-a, a)

def blob_rect(x, y, w, h, rad=18, seed=1, wob=2.2):
    """Rounded rectangle whose sides bow slightly, like a confident pen stroke."""
    r = random.Random(seed)
    p = lambda px, py: f"{px+_j(r,wob*0.4):.1f} {py+_j(r,wob*0.4):.1f}"
    return (f"M{p(x+rad,y)} C{p(x+w*0.35,y-wob)} {p(x+w*0.65,y+wob)} {p(x+w-rad,y)} "
            f"Q{p(x+w,y)} {p(x+w,y+rad)} C{p(x+w+wob,y+h*0.35)} {p(x+w-wob,y+h*0.65)} {p(x+w,y+h-rad)} "
            f"Q{p(x+w,y+h)} {p(x+w-rad,y+h)} C{p(x+w*0.65,y+h+wob)} {p(x+w*0.35,y+h-wob)} {p(x+rad,y+h)} "
            f"Q{p(x,y+h)} {p(x,y+h-rad)} C{p(x-wob,y+h*0.65)} {p(x+wob,y+h*0.35)} {p(x,y+rad)} "
            f"Q{p(x,y)} {p(x+rad,y)} Z")

def blob_circle(cx, cy, rr, seed=1, wob=2.0, n=10):
    r = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n
        k = rr + _j(r, wob)
        pts.append((cx+k*math.cos(a), cy+k*math.sin(a)))
    d = f"M{(pts[0][0]+pts[-1][0])/2:.1f} {(pts[0][1]+pts[-1][1])/2:.1f} "
    for i in range(n):
        a, b = pts[i], pts[(i+1) % n]
        d += f"Q{a[0]:.1f} {a[1]:.1f} {(a[0]+b[0])/2:.1f} {(a[1]+b[1])/2:.1f} "
    return d + "Z"

def box(x, y, w, h, color, label=None, seed=1, size=None, rad=18, dash=False, weight=600):
    f, s, t = PAL[color]
    da = ' stroke-dasharray="7 6"' if dash else ""
    out = f'<g transform="translate(0,0)"><path d="{blob_rect(x,y,w,h,rad,seed)}" fill="{f}" stroke="{s}" stroke-width="2.4" stroke-linejoin="round"{da} filter="url(#sh)"/>'
    if label:
        fs = size or max(13, min(22, h*0.30, w/ (0.62*max(len(label),1))))
        out += (f'<text x="{x+w/2:.1f}" y="{y+h/2:.1f}" text-anchor="middle" dominant-baseline="middle" '
                f'font-size="{fs:.1f}" font-weight="{weight}" fill="{t}" filter="url(#tsh)">{label}</text>')
    return out + "</g>"

def circle(cx, cy, rr, color, label=None, seed=1, size=None):
    f, s, t = PAL[color]
    out = f'<g><path d="{blob_circle(cx,cy,rr,seed)}" fill="{f}" stroke="{s}" stroke-width="2.4" filter="url(#sh)"/>'
    if label:
        fs = size or max(13, min(20, rr*1.5/(0.6*len(label))))
        out += (f'<text x="{cx}" y="{cy}" text-anchor="middle" dominant-baseline="middle" font-size="{fs:.1f}" '
                f'font-weight="600" fill="{t}" filter="url(#tsh)">{label}</text>')
    return out + "</g>"

def arrow(x1, y1, x2, y2, bend=0, color="#475569", hot=False, width=2.4, dash=False):
    mx, my = (x1+x2)/2, (y1+y2)/2
    dx, dy = x2-x1, y2-y1
    L = math.hypot(dx, dy) or 1
    cx, cy = mx - dy/L*bend, my + dx/L*bend
    c = "#F08A24" if hot else color
    m = "aho" if hot else "ah"
    da = ' stroke-dasharray="6 6"' if dash else ""
    return (f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" fill="none" stroke="{c}" '
            f'stroke-width="{width}" stroke-linecap="round"{da} marker-end="url(#{m})"/>')

def note(x, y, text, color="#64748B", size=14, anchor="middle"):
    """Handwritten-style annotation (italic, no container)."""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" dominant-baseline="middle" font-size="{size}" '
            f'font-style="italic" font-weight="500" fill="{color}">{text}</text>')
