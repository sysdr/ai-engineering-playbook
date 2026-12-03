# AGENTS.md (book/)

Rules here add to the root AGENTS.md and win where they differ.

## Commands

```bash
uv run --group book python book/build_part.py III   # build one part's HTML
book/render_part3.sh fig19                           # redraw some figures (needs Chrome)
```

## Rules

- Prose is US English. One paragraph per point, no more.
- Never paste code into a chapter. Pull it with `{{listing:<chapter-folder>/<path>:<tag>|Listing N.M|Caption}}`.
- In figure labels, write `&lt;` for "<"; an unescaped "<" breaks the SVG.
- Look at every rendered page of the PDF before calling a part done.
