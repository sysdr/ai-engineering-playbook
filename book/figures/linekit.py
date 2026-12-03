"""Clean technical line art: uniform hairline strokes, crisp boxes, orthogonal connectors, no shadows."""
INK, MUTED, FAINT, GRID = "#1B2430", "#5B6675", "#C9D1DB", "#EEF2F6"
ACCENT, ACCENT_BG = "#2563EB", "#EEF4FF"
WARN, OK = "#D9480F", "#2F9E44"
FONT = "IBM Plex Sans, sans-serif"
MONO = "IBM Plex Mono, monospace"

def head(w, h):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">
<defs>
 <marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{INK}"/></marker>
 <marker id="aa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{ACCENT}"/></marker>
 <marker id="am" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{MUTED}"/></marker>
 <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="{FAINT}" stroke-width="1.2"/></pattern>
</defs>
<rect width="{w}" height="{h}" fill="#FFFFFF"/>
'''

FS = 1.45

def text(x, y, s, size=13, weight=500, color=INK, anchor="middle", family=None, spacing=None, italic=False):
    fam = f' font-family="{family}"' if family else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    it = ' font-style="italic"' if italic else ""
    size = round(size * FS, 1)
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" dominant-baseline="middle" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}"{fam}{ls}{it}>{s}</text>')

def node(x, y, w, h, label, sub=None, accent=False, dashed=False, fill=None, r=6, size=13):
    stroke = ACCENT if accent else INK
    bg = fill or (ACCENT_BG if accent else "#FFFFFF")
    da = ' stroke-dasharray="4 3"' if dashed else ""
    o = f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{bg}" stroke="{stroke}" stroke-width="{2.2 if accent else 1.4}"{da}/>'
    if sub:
        o += text(x + w/2, y + h/2 - 10, label, size, 600, INK)
        o += text(x + w/2, y + h/2 + 13, sub, size - 3.5, 400, MUTED)
    else:
        o += text(x + w/2, y + h/2 + 0.5, label, size, 600, INK)
    return o + "</g>"

def group(x, y, w, h, title):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FAFBFC" stroke="{FAINT}" stroke-width="1.2"/>'
            + text(x + 14, y + 18, title, 9.5, 600, MUTED, anchor="start", spacing="1.2"))

def store(x, y, w, h, label, sub=None, accent=False):
    """Cylinder for an index or database."""
    s = ACCENT if accent else INK
    bg = ACCENT_BG if accent else "#FFFFFF"
    ry = 7
    o = (f'<g><path d="M{x} {y+ry} L{x} {y+h-ry} A{w/2} {ry} 0 0 0 {x+w} {y+h-ry} L{x+w} {y+ry}" fill="{bg}" stroke="{s}" stroke-width="{2.2 if accent else 1.4}"/>'
         f'<ellipse cx="{x+w/2}" cy="{y+ry}" rx="{w/2}" ry="{ry}" fill="#FFFFFF" stroke="{s}" stroke-width="{2.2 if accent else 1.4}"/>')
    o += text(x + w/2, y + h/2 + (0 if not sub else -6) + 4, label, 13, 600)
    if sub:
        o += text(x + w/2, y + h/2 + 20, sub, 9.5, 400, MUTED)
    return o + "</g>"

def path(points, accent=False, muted=False, dashed=False, arrow=True, width=1.4):
    c = ACCENT if accent else (MUTED if muted else INK)
    m = "aa" if accent else ("am" if muted else "a")
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    da = ' stroke-dasharray="5 4"' if dashed else ""
    me = f' marker-end="url(#{m})"' if arrow else ""
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width}" stroke-linejoin="round"{da}{me}/>'

def badge(x, y, n, color=ACCENT, r=12):
    return (f'<g><circle cx="{x}" cy="{y}" r="{max(r, 12)}" fill="{color}"/>'
            + text(x, y + 0.5, n, 8.5, 700, "#FFFFFF") + "</g>")

def tag(x, y, s, color=MUTED, size=10.5, anchor="middle", bg=True):
    w = len(s) * size * FS * 0.62 + 12
    bx = x - w/2 if anchor == "middle" else x
    o = f'<rect x="{bx}" y="{y-9}" width="{w}" height="18" rx="3" fill="#FFFFFF" stroke="none"/>' if bg else ""
    return o + text(x if anchor == "middle" else x + 5, y, s, size, 500, color, anchor=anchor, family=MONO)
