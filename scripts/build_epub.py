#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Scientific Thought* (C. D. Broad; Harcourt, Brace, New York, and Kegan Paul,
London, 1923).

    python3 scripts/build_epub.py      # writes build/Scientific Thought.epub

Sources, all made from free readings of the scan and settled on the scan itself:
  proofreading/text-final.md     the text, page by page (scripts/layout.py, notes.py, find_italics.py)
  proofreading/index.md          the index, an entry to a line ("- " a sub-entry)
  proofreading/about.html        the note on the text
  artwork/figures/figNN.png      the twenty-six figures, cut from the scan (scripts/crop_figures.py)

Markup of text-final.md, beyond paragraphs ("+ " carries a paragraph on from the page before) and *italic*:
  # Dedication, # Preface           the dedication (its lines {inscription}) and the Preface
  # Part I: title                   a Part's half-title
  ## Introduction: title, ## Chapter I: title     a chapter
  {epigraph} prose, {epiverse} a line of verse, {epiverse-gap}, {epicite} the source   a chapter's motto
  {reading} entry, {reading+} entry   the books "that may be consulted with profit"; + is a ditto
  {eq} TeX, {eq (N)} TeX, {eq=} TeX   a displayed equation, numbered, or one carrying on the last (scripts/formula.py)
  $TeX$                             mathematics within the line
  {center} text                     a line set in the middle
  {figure N}                        a figure
  | line                            a line of verse quoted in the text
  {signature}, {dateline}           the Preface's signature and date
  [^1], [^1]: text                  a footnote, its mark and its text

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDF; the printed page is PDF - 8 (the book numbers
its pages from the dedication, p. 1; the title leaf is unnumbered).

What the edition adds: the index's page numbers link to their pages; each footnote links to its text and back.
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formula  # noqa: E402
import layout  # noqa: E402
import text as page_text  # noqa: E402
from figure_alt import FIGURE_ALT  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
FIGURES = ROOT / "artwork" / "figures"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "Scientific Thought"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/scientific-thought/1923"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/scientific-thought"
SCAN = "https://archive.org/details/scientificthough00broauoft"

OFFSET = 8
FIRST, LAST = 9, 556            # the dedication (p. 1) to the last page of Chapter XIII (p. 548)
CONTENTS_PDF = (15, 16)         # pp. 7-8, made apart
INDEX_PAGE, LAST_PAGE = 549, 555
COLUMN = 1480                   # the text's width on the page images, in pixels: a figure is set at its printed share


def page_label(pdf):
    return str(pdf - OFFSET)


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
M_OPEN, M_CLOSE = "\ue200", "\ue201"
NBSP = "\u00a0"
NOTES = {}             # the footnote's number -> its text
NOT_SMALL_CAPS = {"AB", "CD", "ABC", "BC", "SS", "OP", "AI", "BI", "OO", "FB"}   # points and lines, not words


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals as small capitals; not numerals (XIV) or the names of points (AB)."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w) or w in NOT_SMALL_CAPS:
            return w
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;.])[A-Z][A-Z’]*[A-Z](?![\w’.₀-₉])", sc, s)


def math_html(src):
    try:
        return f'<span class="math">{formula.html(src)}</span>'
    except Exception as e:  # noqa: BLE001
        sys.exit(f"mathematics not understood: {src!r}: {e}")


REF = [None]           # the open chapter's footnotes: a mark anywhere in it is linked


def typeset(s, note_ref=None, caps=True):
    """Mathematics ($...$) apart; escape, then italics (*...*), capitals, the note's mark, page markers."""
    note_ref = note_ref or REF[0]
    maths = []

    def hold(m):
        maths.append(m.group(1))
        return f"{M_OPEN}{len(maths) - 1}{M_CLOSE}"
    s = re.sub(r"\$([^$]+)\$", hold, s)
    if "$" in s:
        sys.exit(f"a lone dollar sign: {s[:120]!r}")
    if s.count("*") % 2:
        sys.exit(f"unbalanced emphasis: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    if caps:
        s = small_caps(s)
    if note_ref:
        s = re.sub(r"\[\^(\d+)\]", lambda m: note_ref(m.group(1)), s)
    if re.search(r"\[\^\d+\]|\{[a-z]", s):
        sys.exit(f"markup not understood: {s[:120]!r}")
    s = s.replace(". . . .", f".{NBSP}.{NBSP}.{NBSP}.").replace(". . .", f".{NBSP}.{NBSP}.")
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    s = re.sub(M_OPEN + r"(\d+)" + M_CLOSE, lambda m: math_html(maths[int(m.group(1))]), s)
    return s


def strip_marks(s):
    return re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s)


def plain(s):
    """A heading for the contents and the tab: no marks, asterisks or mathematics markup."""
    s = strip_marks(s).replace("*", "")
    return re.sub(r"\$([^$]+)\$", lambda m: formula.plain(m.group(1)), s)


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, title, file, kicker=None):
        self.kind, self.first, self.title, self.file, self.kicker = kind, first, title, file, kicker
        self.marks = ""
        self.blocks = []          # [kind, ...]
        self.chapters = []        # a Part's chapters


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def sections_from_text(pages, words):
    secs = []
    sec = None
    part = None
    pending = []                  # page labels not yet placed

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    def new(s):
        nonlocal sec
        sec = s
        sec.marks = mark()
        secs.append(sec)

    def last_text_block():
        for b in reversed(sec.blocks):
            if b[0] == "p":
                return b
            if b[0] != "figure":
                return None
        return None

    def group(kind, item):
        """Add to the block of this kind just before, or start one."""
        if sec.blocks and sec.blocks[-1][0] == kind:
            sec.blocks[-1][1].append(item)
        else:
            sec.blocks.append([kind, [item], None])

    for pdf in range(FIRST, LAST + 1):
        if pdf in CONTENTS_PDF:
            continue
        pending.append(page_label(pdf))
        if pdf == 10:
            new(Section("front", pdf, "Epigraph", "epigraph.xhtml"))
        for line in pages.get(pdf, []):
            if line == "# Dedication":
                new(Section("front", pdf, "Dedication", "dedication.xhtml"))
                continue
            if line == "# Preface":
                new(Section("front", pdf, "Preface", "preface.xhtml"))
                continue
            m = re.match(r"# Part ([IVX]+): (.+)", line)
            if m:
                new(Section("part", pdf, m.group(2), f"part{roman_value(m.group(1))}.xhtml", f"Part {m.group(1)}"))
                part = sec
                continue
            m = re.match(r"## Introduction: (.+)", line)
            if m:
                new(Section("chapter", pdf, m.group(1), "introduction.xhtml", "Introduction"))
                part.chapters.append(sec)
                continue
            m = re.match(r"## Chapter ([IVX]+): (.+)", line)
            if m:
                new(Section("chapter", pdf, m.group(2), f"chapter{roman_value(m.group(1)):02d}.xhtml",
                            f"Chapter {m.group(1)}"))
                part.chapters.append(sec)
                continue
            m = re.match(r"\{(epigraph|epiverse)\} (.+)", line)
            if m:
                group("epigraph", (m.group(1), mark() + m.group(2)))
                continue
            if line == "{epiverse-gap}":
                group("epigraph", ("gap", mark()))
                continue
            m = re.match(r"\{epicite\} (.+)", line)
            if m:
                if not sec.blocks or sec.blocks[-1][0] != "epigraph":
                    sys.exit(f"page {pdf}: a source with no epigraph before it")
                sec.blocks[-1][2] = mark() + m.group(1)
                continue
            m = re.match(r"\{(inscription|signature|dateline)\} (.+)", line)
            if m:
                group(m.group(1), mark() + m.group(2))
                continue
            m = re.match(r"\{reading(\+?)\} (.+)", line)
            if m:
                group("reading", (bool(m.group(1)), mark() + m.group(2)))
                continue
            m = re.match(r"\{eq(=?)(?: (\([^)]+\)\.?))?\} (.+)", line)
            if m:
                sec.blocks.append(["eq", mark(), m.group(3), m.group(2), bool(m.group(1))])
                continue
            m = re.match(r"\{center\} (.+)", line)
            if m:
                sec.blocks.append(["center", mark() + m.group(1)])
                continue
            m = re.match(r"\| (.+)", line)
            if m:
                group("verse", mark() + m.group(1))
                continue
            m = re.match(r"\{figure (\d+)\}", line)
            if m:
                sec.blocks.append(["figure", mark(), int(m.group(1))])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                NOTES[m.group(1)] = m.group(2)
                continue
            if line.startswith("+ "):
                rest = line[2:]
                prev = last_text_block()
                if prev is None:
                    if sec.blocks and sec.blocks[-1][0] in ("eq", "center", "verse"):
                        sec.blocks.append(["p", mark() + rest, "cont"])
                        continue
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#>|]|\[\^", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            sec.blocks.append(["p", mark() + line, None])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks=""):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    out += f'<h1 class="chapter-title">{"" if kicker else marks}{h}</h1>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


def figure_file(n):
    return f"figure-{n:02d}.png"


def figure_html(marks, n):
    with Image.open(FIGURES / f"fig{n:02d}.png") as im:
        w, h = im.size
    share = min(100, round(100 * w / COLUMN))
    return (f'<div class="figure line-drawing">{typeset(marks)}<p class="figure-img"><img src="images/{figure_file(n)}" '
            f'width="{w}" height="{h}" style="width: {share}%" alt="{html.escape(FIGURE_ALT[n])}"/></p></div>')


def equation_html(marks, src, num, carry, cont):
    cls = "equation cont" if (carry or cont) else "equation"
    no = f'<span class="eqno">{html.escape(num)}</span>' if num else ""
    return (f'<p class="{cls}" role="math" aria-label="{html.escape(formula.plain(src))}">{typeset(marks)}'
            f'{formula.html(src)}{no}</p>')


class Notes:
    """The chapter's footnotes, set at its end, each linked to its mark and back."""

    def __init__(self):
        self.used = []

    def ref(self, n):
        if n not in NOTES:
            sys.exit(f"reference {n} but no such note")
        self.used.append(n)
        return (f'<a class="fn-ref" id="fnref-{n}" href="#fn-{n}" epub:type="noteref" role="doc-noteref">'
                f'<sup>*</sup></a>')

    def html(self):
        if not self.used:
            return ""
        rows = [f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{n}"><p>'
                f'<a class="fn-back" href="#fnref-{n}" title="Back to the text">*</a> {typeset(NOTES[n])}</p></aside>'
                for n in self.used]
        head = "Notes" if len(self.used) > 1 else "Note"
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                f'<h2 class="footnotes-heading">{head}</h2>' + "\n".join(rows) + "</section>")


def body_html(sec, notes):
    out = []
    after = "heading"
    for b in sec.blocks:
        kind = b[0]
        if kind == "p":
            bare = strip_marks(b[1])
            if b[2] == "cont":
                cls = ' class="cont"'
            elif after == "heading":
                cls = ' class="first"'
            elif after in ("display", "eq") and re.match(r"[a-z]", bare):
                cls = ' class="cont"'
            else:
                cls = ""
            out.append(f"<p{cls}>{typeset(b[1], notes.ref)}</p>")
        elif kind == "epigraph":
            rows = []
            for k, t in b[1]:
                if k == "gap":
                    rows.append(f'<p class="epigraph-gap" aria-hidden="true">{typeset(t)}</p>')
                elif k == "epiverse":
                    rows.append(f'<p class="epigraph-line">{typeset(t)}</p>')
                else:
                    rows.append(f'<p class="epigraph-text">{typeset(t)}</p>')
            verse = all(k != "epigraph" for k, _ in b[1])
            src = f'<p class="epigraph-attr">{typeset(b[2])}</p>' if b[2] else ""
            out.append(f'<div class="epigraph{" verse" if verse else ""}">{"".join(rows)}{src}</div>')
        elif kind == "inscription":
            rows = "".join(f'<p class="inscription{" name" if i == 1 else ""}">{typeset(t, caps=False)}</p>'
                           for i, t in enumerate(b[1]))
            out.append(f'<div class="inscription">{rows}</div><hr class="ornament-rule"/>')
        elif kind == "reading":
            rows = []
            for ditto, t in b[1]:
                if ditto:
                    rows.append(f'<p class="reading ditto"><span class="ditto-mark" title="the same">„</span> '
                                f'{typeset(t)}</p>')
                else:
                    rows.append(f'<p class="reading">{typeset(t)}</p>')
            out.append('<div class="reading-list">' + "".join(rows) + "</div>")
        elif kind == "eq":
            out.append(equation_html(b[1], b[2], b[3], b[4], after == "eq"))
        elif kind == "center":
            out.append(f'<p class="centered">{typeset(b[1], notes.ref)}</p>')
        elif kind == "verse":
            out.append('<blockquote class="verse">' + "".join(f'<p class="verse-line">{typeset(t)}</p>'
                                                               for t in b[1]) + "</blockquote>")
        elif kind == "figure":
            out.append(figure_html(b[1], b[2]))
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        elif kind == "dateline":
            out.append('<div class="dateline">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        if kind == "epigraph":
            after = "heading"
        elif kind == "eq":
            after = "eq"
        elif kind in ("figure", "center", "verse"):
            after = "display"
        else:
            after = "text"
    return out


def doc_title(sec):
    return f"{sec.kicker}: {plain(sec.title)}" if sec.kicker else plain(sec.title)


def section_doc(sec):
    notes = Notes()
    REF[0] = notes.ref
    lone = sec.file in ("dedication.xhtml", "epigraph.xhtml")
    if sec.kind == "part":
        head = (f'<div class="part-header solo"><p class="part-number">{typeset(sec.marks)}{sec.kicker}</p>'
                f'<h1 class="part-title">{typeset(sec.title)}</h1></div>')
    elif lone:
        head = typeset(sec.marks)
    else:
        head = header(typeset(sec.title), sec.kicker, typeset(sec.marks))
    body = "\n".join(body_html(sec, notes))
    if lone:
        body, head = f'<div class="dedication-page">{head}{body}</div>', ""
    REF[0] = None
    return page_doc(doc_title(sec), head + body + notes.html())


def index_doc(page_file):
    """The index as printed, each page number linked to its page."""
    linked = 0

    def link(m):
        nonlocal linked
        n = m.group(1)
        if n not in page_file:
            sys.exit(f"index: page {n} is not in the book")
        linked += 1
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'

    rows, letters, letter = [], [], None
    marks = ""
    src = re.sub(r"<!--(?! Page \d+ -->).*?-->", "", INDEX_MD.read_text(encoding="utf-8"), flags=re.S)
    for line in src.splitlines():
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            marks += pb(page_label(int(m.group(1))))
            continue
        if not line.strip():
            continue
        sub = line.startswith("- ")
        if sub:
            line = line[2:]
        else:
            c = re.sub(r"^[‘“*]+", "", line)[0].upper()
            if c != letter:
                letter = c
                letters.append(c)
                rows.append(f'<h2 class="idx-letter" id="idx-{c}">{c}</h2>')
        body = typeset(line, caps=False)
        body = re.sub(r"(?<![\w.;&#–])(\d{1,3})(?![\w-])", link, body)
        rows.append(f'<p class="idx-entry{" idx-sub" if sub else ""}">{marks}{body}</p>')
        marks = ""
    motto = ('<div class="epigraph verse"><p class="epigraph-line">“How index-learning turns no student pale</p>'
             '<p class="epigraph-line">Yet holds the eel of Science by the tail.”</p>'
             '<p class="epigraph-attr">(<span class="sc">Pope</span>, <i>The Dunciad</i>.)</p></div>')
    out = [header("Index"), motto,
           '<p class="readers-note first">The book’s index. Tap a page number to go to that page.</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">1923 · Anamnesis Edition</p>
  <h1 class="book-title">Scientific Thought</h1>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">C. D. Broad</p>
  <p class="book-author-sub"><span class="sc">M.A.</span>, Litt.D.<br/>
  <i>Sometime Fellow of Trinity College, Cambridge<br/>
  Professor of Philosophy in the University of Bristol<br/>
  Author of “Perception, Physics and Reality”</i></p>
  <p class="colophon-small">New York · Harcourt, Brace &amp; Company, Inc.<br/>
  London · Kegan Paul, Trench, Trubner &amp; Co., Ltd. · 1923</p>
  <p class="colophon-small">Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


# The Contents as printed (pp. 7-8): each chapter's first page
CONTENTS = [("Introduction", 11), ("Chapter I", 26), ("Chapter II", 53), ("Chapter III", 85), ("Chapter IV", 114),
            ("Chapter V", 155), ("Chapter VI", 179), ("Chapter VII", 227), ("Chapter VIII", 239),
            ("Chapter IX", 284), ("Chapter X", 344), ("Chapter XI", 405), ("Chapter XII", 452),
            ("Chapter XIII", 488)]


def contents_page(secs):
    """The Contents as printed, each chapter and Part linked."""
    chapters = [s for s in secs if s.kind == "chapter"]
    if [(s.kicker, page_label(s.first)) for s in chapters] != [(k, str(p)) for k, p in CONTENTS]:
        sys.exit(f"the chapters are not the Contents: {[(s.kicker, page_label(s.first)) for s in chapters]}")
    intro = chapters[0]
    rows = ['<ul class="toc-list">',
            '<li><a href="preface.xhtml">Preface</a> <span class="toc-pg">3</span></li>',
            f'<li><a href="{intro.file}">Introduction: {typeset(intro.title)}</a> '
            f'<span class="toc-pg">{page_label(intro.first)}</span></li>']
    for s in secs:
        if s.kind == "part":
            mark = pb("8") if s.kicker == "Part II" else ""
            rows.append(f'</ul><h2 class="toc-group">{mark}<a href="{s.file}">{s.kicker}</a></h2>'
                        f'<p class="toc-summary"><i>{typeset(s.title)}</i></p><ul class="toc-list">')
        elif s.kind == "chapter" and s is not intro:
            rows.append(f'<li><a href="{s.file}">{s.kicker.replace("Chapter ", "")}. {typeset(s.title)}</a> '
                        f'<span class="toc-pg">{page_label(s.first)}</span></li>')
    rows.append(f'<li><a href="index.xhtml">Index</a> <span class="toc-pg">{INDEX_PAGE}</span></li>')
    rows.append('<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Contents", marks=pb("7")) + "\n".join(rows))


def nav_doc(secs, page_targets):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="dedication.xhtml">Dedication</a></li>',
           '<li><a href="preface.xhtml">Preface</a></li>', '<li><a href="contents.xhtml">Contents</a></li>']
    for s in secs:
        if s.kind == "part":
            toc.append(f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a><ol>' + "".join(
                f'<li><a href="{c.file}">{html.escape(doc_title(c))}</a></li>' for c in s.chapters) + "</ol></li>")
    toc.append('<li><a href="index.xhtml">Index</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    first = next(s for s in secs if s.kind == "part")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="{first.file}">Part I</a></li>
<li><a epub:type="index" href="index.xhtml">Index</a></li>
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        mt = "image/jpeg" if img.endswith(".jpg") else "image/png"
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="{mt}"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>{TITLE}</dc:title>
<dc:creator id="author">C. D. Broad</dc:creator>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1923</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>C. D. Broad's first large book: a clear and witty critical examination of the concepts of physics. Part I takes the traditional ideas of space, time, motion and matter, the principle of extensive abstraction, and the special and general theories of relativity; Part II traces them to their basis in sensation and perception, with Broad's theory of sensa and his account of the specious present. The first edition (Harcourt, Brace, New York, and Kegan Paul, London, 1923), rebuilt from a scan, keeping its page numbers, its twenty-six figures, its equations and its index.</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, the printed page numbers, a linked index and footnotes, a plain reading of each displayed equation, and a text description of each figure.</meta>
<meta property="pageBreakSource">Scientific Thought, Harcourt, Brace, New York, 1923</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)

    docs = {}
    with Image.open(COVER) as im:
        cw, ch = im.size
    docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                   f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    for s in secs:                      # the dedication, its motto and the Preface come before the Contents
        if s.kind == "front":
            docs[s.file] = section_doc(s)
    docs["contents.xhtml"] = contents_page(secs)
    for s in secs:
        if s.kind != "front":
            docs[s.file] = section_doc(s)
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    page_targets.sort(key=lambda t: int(t[0]))
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=int)}")
    lost = [str(n) for n in range(1, LAST_PAGE + 1) if str(n) not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    nnotes = "".join(docs.values()).count('class="fn-ref"')
    if nnotes != len(NOTES):
        sys.exit(f"{len(NOTES)} notes but {nnotes} marks")

    files = list(docs)
    images = ["cover.jpg"] + [figure_file(n) for n in sorted(FIGURE_ALT)]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURES / img.replace("figure-", "fig")
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{len(page_targets)} page markers, {nlinks} index links, {nnotes} footnotes")


if __name__ == "__main__":
    main()
