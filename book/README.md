# Book build

Markdown/HTML chapters + tested code + SVG figures → HTML → PDF (WeasyPrint).

```bash
book/render_figures.sh                       # SVG figures → PNG (needs Chrome)
uv run --group book python book/build.py     # assembles book/sample.html, pulling listings by snippet tag
uv run --group book python -c "import weasyprint; weasyprint.HTML('book/sample.html', base_url='book/').write_pdf('book/sample/AI-Engineering-Playbook-sample.pdf')"
```

- `chapters.py` is the single source for the chapter list, page budget and labs; the contents pages are generated from it.
- `theme/book.css` is the design system; `theme/design.html` documents it.
- `figures/svgkit.py` draws the hand-drawn style shapes (bowed edges, soft shadows, centred labels).
