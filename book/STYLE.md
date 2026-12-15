# House style sheet

Base reference: The Chicago Manual of Style. These house choices apply on top of it.

- **Spelling:** US English, Merriam-Webster first spellings: behavior, summarize, canceled, afterward, toward. Quoted names keep their own spelling.
- **Serial comma:** not used, except where a list would otherwise be ambiguous. A comma does go before "but", "and" or "or" that joins two independent clauses.
- **Numbers:** numerals for every measured quantity ("5 chunks", "3 hours"); words for small counts in plain prose ("two lists").
- **Headings:** sentence case; code in a heading is set in mono.
- **Terms:** recall@k, nDCG@10, RAG, LLM, MCP, A2A; "fine-tune" (verb and noun for the result), "fine-tuning" (the process).
- **Word list:** ID and IDs (not id); multipart, multistep, handwritten, keywords, username, login (noun) and log in (verb), sign-in (noun) and sign in (verb), trade-off, follow-up (noun), percent in words and % with numerals, KV cache, int8 and int4, FP8, BF16, GPU-hours, MinHash, LoRA, QLoRA, DPO, GRPO, PSI.
- **Cross-references:** "Chapter 42", "Section 19.8", "Figure 19.2", "Listing 19.3" in prose, including inside parentheses; "Ch. 42" only in tables and the chapter-opener metadata.
- **Citations:** author and year as a link in the text, full entry in further reading, with the date the source was opened.
- **Credits:** every figure adapted from a paper says "adapted from" in its caption and is logged in the permissions log.

## Copyedit checks

Run before every build of the whole book. Each one has been run on Parts III to VI.

- Spelling against a US dictionary, with the book's technical words reviewed by hand.
- UK variants (-ise, -our, -yse, -tre, -lled, whilst, towards) and the word list above.
- Every Section, Figure and Listing reference points at one that exists, and numbering is sequential in each chapter.
- "Ch." only in tables; serial commas removed from lists; repeated words; straight quotes in prose.
- A grammar pass with LanguageTool (en-US), each hit reviewed by hand rather than applied blindly.
- Every figure and code listing looked at in the rendered PDF: no clipped code, no overlapping labels.

## Print rules

- Trim 7.5 x 9.25 in. Inside margin 0.85 in, outside 0.7 in (meets KDP's 0.75 in gutter for 501 to 700 pages).
- Print PDFs carry 0.125 in bleed and crop marks (`python book/print.py`); the cover is a separate wraparound file.
- Table rules at least #CBD5E1 and 0.6 pt; small text no lighter than #64748B, so a black-ink print stays legible.
- Accent shapes in figures use a 2.2 pt stroke, so "this chapter's work" still stands out in greyscale.
