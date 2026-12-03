"""Build the print interior: no cover (it is a separate wraparound file), 0.125 in bleed and crop marks.

Run build.py first, then: python book/print.py
"""
import re
from pathlib import Path
import weasyprint

BOOK = Path(__file__).resolve().parent
s = (BOOK / "sample.html").read_text()
s = re.sub(r'<section class="cover">.*?</section>\s*',
           '<section class="halftitle"><div>AI Engineering Playbook</div>'
           '<p>Sample print interior. The cover is a separate wraparound file.</p></section>\n',
           s, count=1, flags=re.S)
EXTRA = """<style>
@page { bleed: 0.125in; marks: crop; }
@page halftitle { @top-right{content:none} @bottom-right{content:none} @top-left{content:none} @bottom-left{content:none} }
.halftitle { page: halftitle; break-after: page; padding-top: 2.6in; text-align: center; }
.halftitle div { font: 600 22pt 'IBM Plex Sans'; color:#0F172A; }
.halftitle p { font: 400 8.5pt 'IBM Plex Sans'; color:#64748B; margin-top: 10pt; }
.co-band { margin: -0.875in -0.825in 0 -0.85in !important; padding: 0.675in 0.825in 0.25in 0.85in !important; height: 1.375in !important; }
@page chapter:right { @right-middle { width: 0.365in; margin-left: 0.46in; margin-right: -0.125in; padding-right: 0.125in; } }
@page chapter:left  { @left-middle  { width: 0.365in; margin-right: 0.46in; margin-left: -0.125in; padding-left: 0.125in; } }
</style></head>"""
s = s.replace("</head>", EXTRA, 1)
weasyprint.HTML(string=s, base_url=str(BOOK) + "/").write_pdf(BOOK / "sample/AI-Engineering-Playbook-sample-print.pdf")
print("print pdf ok")
