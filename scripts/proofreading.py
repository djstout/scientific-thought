"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page,
and a correction must keep the page's count of lines: the lines' geometry, the headings (layout.STRUCTURE) and the
hand-set lines are found by their place on the page. A line to drop becomes empty; a signature or date set at the right
of a line stays on it (layout.split_signatures sets it on a line of its own).

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    # the large initials that open the Summary and Chapter I, which the readings break up
    (9, "ISTORY discloses", "History discloses"),
    (9, "He: course of events", "the course of events"),
    (11, "r VHE topic", "The topic"),
    (82, "birth | of its", "birth of its"),        # a pencil stroke in the margin
    (15, "(i) _ to live", "(i) to live"),          # a pencil stroke
    (57, "physical states-", "physical states"),   # a speck after the word, not a hyphen
    # words the readings ran together or misread alike
    (26, "relapse. Thisrelapse", "relapse. This relapse"),
    (65, "we allaccept", "we all accept"),
    (56, "his finalenjoyment", "his final enjoyment"),
    (68, "[tremained incontemplation", "It remained in contemplation"),
    (51, "of metaphysies into", "of metaphysics into"),
    (32, "of physies displays", "of physics displays"),
    (32, "willobviously remain", "will obviously remain"),
    (74, "sclous urge", "scious urge"),
    (37, "tion ‘towards", "tion towards"),          # a pencil mark
    (72, "mony. |", "mony."),                        # a pencil mark
    (25, "the organ of |", "the organ of"),          # a pencil mark
    (54, "metaphysics, / We", "metaphysics. We"),    # a pencil mark over the full stop
    (73, "\nfeeling\n", "\nfeeling.\n"),          # the full stop the readings lost
    # the book's misprints (proofreading/book-errors.md)
    (46, "marvels of achitectonic", "marvels of architectonic"),
    (62, "the presumptous,", "the presumptuous,"),
]


CORRECTIONS_1927 = []      # (none: the 1902 printing is followed throughout)


# Dates in italic the readings garbled (9th as "2th" or "gtA", 10th as "loth"), each read on the scan: on its page,
# every occurrence of the old text becomes the new
DATES_ON_PAGE = []
