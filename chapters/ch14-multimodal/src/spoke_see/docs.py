"""PDFs arrive two ways: with a text layer (born digital) or as pictures of pages (scanned)."""

from __future__ import annotations

import io

from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader

from .images import fit, image_tokens

INVOICES = [
    "NORTHGATE TIRES\nInvoice INV-26007   Date 2026-10-02\n2 x Club jersey, medium @ 44.00\n"
    "Subtotal 88.00   Tax 7.26   TOTAL 95.26 USD",
    "RIDGELINE COMPONENTS\nInvoice INV-26000   Date 2026-11-19\n17 x Alloy handlebar @ 38.50\n"
    "5 x Disc brake pads @ 12.80\nSubtotal 718.50   Tax 59.28   TOTAL 777.78 USD",
    "ALDER CYCLE SUPPLY\nInvoice INV-26014   Date 2026-10-23\n6 x Brake pads @ 12.80\n"
    "10 x Road tire 700x32 @ 21.75\nSubtotal 294.30   Tax 24.28   TOTAL 318.58 USD",
]


def text_pdf(text: str) -> bytes:
    pdf = FPDF(format="Letter")
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    for line in text.splitlines():
        pdf.cell(0, 8, line, new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def scanned_pdf(text: str) -> bytes:
    """A page photographed or scanned: pixels only, no text layer."""
    img = Image.new("RGB", (1275, 1650), "#FBFAF7")           # Letter at 150 dpi
    d = ImageDraw.Draw(img)
    for i, line in enumerate(text.splitlines()):
        d.text((110, 140 + i * 48), line, font=ImageFont.load_default(28), fill="#222222")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    pdf = FPDF(format="Letter")
    pdf.add_page()
    pdf.image(io.BytesIO(buf.getvalue()), x=0, y=0, w=pdf.w)
    return bytes(pdf.output())


def samples() -> list[tuple[str, bytes]]:
    out = [(f"digital-{i}", text_pdf(t)) for i, t in enumerate(INVOICES)]
    out += [(f"scanned-{i}", scanned_pdf(t)) for i, t in enumerate(INVOICES)]
    return out


# --8<-- [start:route]
def route(pdf: bytes, max_edge: int = 1568) -> dict:
    """Send text when the PDF has it; send page images only when it does not."""
    reader = PdfReader(io.BytesIO(pdf))
    text = "\n".join(p.extract_text() or "" for p in reader.pages)
    if len(text.strip()) > 50:                                 # (1) a real text layer
        return {"path": "text", "tokens": len(text) // 4, "content": text}
    pages = [img.image for p in reader.pages for img in p.images]   # (2) scanned pages
    tokens = 0
    for page in pages:
        scale = fit(page.size, max_edge)
        tokens += image_tokens(round(page.width * scale), round(page.height * scale))
    return {"path": "image", "tokens": tokens, "content": pages}    # (3) vision, at a price
# --8<-- [end:route]
