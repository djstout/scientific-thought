<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: Scientific Thought, by C. D. Broad, 1923" width="260">
</p>

<h1 align="center">Scientific Thought</h1>

<p align="center">
  <em>By C. D. Broad · Harcourt, Brace, New York, and Kegan Paul, London, 1923</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/scientific-thought/releases/latest/download/Scientific.Thought.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/scientific-thought/releases/latest/download/Scientific.Thought.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/scientific-thought/releases/latest/download/Scientific.Thought.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/scientificthough00broauoft/scientificthough00broauoft.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/scientific-thought/releases">All releases</a>
</p>

---

*Scientific Thought* is C. D. Broad's first large book, and one of the clearest and wittiest accounts of what the
physics of space, time and matter really claims. Part I takes the traditional concepts of mathematical physics (space,
time and change, absolute and relative motion, Newton's laws and gravitation) and follows their gradual modification,
through Whitehead's principle of extensive abstraction, to the special and general theories of relativity, worked out
with their equations. Part II goes down to the basis of all of them in sensation and perception: Broad's theory of
sensa, the positions, shapes and dates of sensa and of physical objects, the specious present, and the physiological
conditions of sensation. Each chapter opens with a motto, most of them from Lewis Carroll. This Anamnesis Edition
rebuilds the first edition from a scan, so you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/scientific-thought/releases/latest/download/Scientific.Thought.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: every page number in the index is a link. |
| [**PDF**](https://github.com/djstout/scientific-thought/releases/latest/download/Scientific.Thought.pdf) | For a computer, or for printing: 535 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/scientific-thought/releases/latest/download/Scientific.Thought.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/scientificthough00broauoft/scientificthough00broauoft.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/scientificthough00broauoft), from the
University of Toronto.

## Why this edition

The book is in the public domain in the United States, but there is no good e-book of it: only scans and their raw
OCR.

That OCR is very hard to read here. Broad works the relativity chapters out in displayed equations, with fractions,
roots and subscripted clocks and observers (*t*₁C, *k*₂₁, *x*_B), and in Part II he names his sensa, fields and
observers with letters and subscripts (*s*₁ . . . *s*ₙ, F₁, α, β, γ). The OCR garbles or loses all of these, drops
the twenty-six diagrams, and keeps no italics.

## What the edition adds

- **The mathematics, as type.** Every displayed equation was written out by hand from the scan and set with real
  fractions and roots, with its number; every letter with a subscript, prime or bar in the text is set as type and
  checked on the scan. A screen reader reads each equation from a plain version of it.
- **The figures.** All twenty-six diagrams are taken from the scan and cleaned, each with a description for screen
  readers.
- **The index, linked.** All 634 of its page numbers are links to their pages.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye.
- **The 1923 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers,
  and the index matches them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by free readings: the Internet Archive's OCR of this copy and
of two other scanned copies printed from the same plates, and Apple Vision's reading of all three. Where they differ,
the reading most of them share was taken, and every place where that did not settle it was checked on the scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py) and the hand-set passages in
  [`proofreading/hand.md`](proofreading/hand.md), each checked against the scan. The book's own misprints are
  listed in [`proofreading/book-errors.md`](proofreading/book-errors.md) with the words as printed.
- Paragraphs, headings, mottoes, reading lists and equations were laid out from the position of every printed line.
- The index was set from the scan entry by entry.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/scientific-thought/issues) with the page number, what the edition says,
and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG, and the page images and OCR of the three copies from the Internet Archive (see
`scripts/read_scan.py`, `scripts/read_witnesses.py` and `docs/plan.md`). Their readings and the settled text are
already in `proofreading/`, so the steps from `layout.py` on need none of them.

```sh
python3 scripts/reconcile.py     # the readings compared and settled
python3 scripts/layout.py        # the text laid out from the settled readings, the line geometry and hand.md
python3 scripts/notes.py         # the footnotes
python3 scripts/find_italics.py  # the italics, from the slant of each word
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/Scientific Thought.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover, and the figures cut from the scan (scripts/crop_figures.py)
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the two other copies
  reconcile.py         the readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, mottoes, equations and the figures' places, from each line's position
  formula.py           the equations, written in a small TeX-like notation, as XHTML
  notes.py             the footnotes
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics
  index_draft.py       the index in column order, a draft for proofreading/index.md
  crop_figures.py      cuts the figures from the scan (figure_alt.py: their descriptions)
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
proofreading/    the readings, the settled text, the hand-set passages, the index, the italics, the book's own
                 mistakes, and the note on the text
docs/            the plan
build/           the EPUB (the PDF and MOBI are attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States only.** The book was published in 1923, and works
published in the United States in 1923 entered the public domain there in 2019. Elsewhere it is not yet: Broad died in
1971, so in the UK, the EU and other countries that count seventy years from the author's death, it stays in copyright
until the end of 2041. If you are outside the US, check your own country's rules before downloading or sharing it.

The scan comes from the [Internet Archive](https://archive.org/details/scientificthough00broauoft).
