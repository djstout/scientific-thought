#!/usr/bin/env python3
"""Broad's displayed equations, written in a small TeX-like notation, as XHTML with CSS fractions and radicals.

    import formula; formula.html(r"t = k\\left(t_B + \\frac{vx_B}{c^2}\\right)")
    python3 scripts/formula.py 't_2 = \\frac{2lc}{c^2 - v^2}'      # prints the XHTML and the plain reading

The notation (each equation is written from the scan, in proofreading/hand.md or in scripts/layout.py):
  a_1  a_{12}  c^2  c^{-1}       sub- and superscripts (a group in braces, or one character)
  \\frac{num}{den}               a fraction, set with a rule;  \\sqrt{x}  a square root with its vinculum
  \\left( … \\right)  \\{ \\}       large brackets and braces (taller than a fraction)
  \\text{and}                    words in roman;  \\partial ∂  \\div ÷  \\cdot ·  \\pm ±  \\quad a wide space
  \\alpha … \\omega, \\theta …     Greek letters;  \\prime or ' ′
  \\mathrm{F}_1  roman letters;  \\bar{d}  a letter with a bar over it ("not-d", p. 500);  \\qquad two wide spaces
A lowercase Latin letter is a variable and set in italic, as the book prints it; capitals, figures and Greek are roman.
A hyphen between terms is a minus. The XHTML needs book.css (span.frac, span.sqrt, span.big). Every equation also
gets a plain reading for the alt text and for check_epub: fractions as a/(b), roots as √(x).
"""
import html as _html
import re
import sys

GREEK = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "zeta": "ζ", "eta": "η",
         "theta": "θ", "iota": "ι", "kappa": "κ", "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π",
         "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
         "Delta": "Δ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω", "Sigma": "Σ", "Lambda": "Λ", "Theta": "Θ"}
SYMBOLS = {"partial": "∂", "div": "÷", "cdot": "·", "pm": "±", "prime": "′", "infty": "∞", "times": "×",
           "ldots": "…", "quad": "\u2003", "qquad": "\u2003\u2003", "therefore": "∴", "sin": "sin", "cos": "cos", "log": "log", ",": "\u202f", "{": "{", "}": "}", "|": "|"}
OPS = {"=": "=", "+": "+", "-": "−", "÷": "÷", "<": "&lt;", ">": "&gt;", "±": "±"}


class Parser:
    def __init__(self, src):
        self.s, self.i = src, 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def group(self):
        """One argument: {…} or a single character or command."""
        self.skip()
        if self.peek() == "{":
            self.i += 1
            nodes = self.seq("}")
            self.i += 1
            return nodes
        return self.atom()

    def skip(self):
        while self.peek() == " ":
            self.i += 1

    def atom(self):
        c = self.peek()
        if c == "\\":
            m = re.compile(r"\\([A-Za-z]+|.)").match(self.s, self.i)
            self.i = m.end()
            name = m.group(1)
            if name == "frac":
                return [("frac", self.group(), self.group())]
            if name == "sqrt":
                return [("sqrt", self.group())]
            if name == "text":
                self.skip()
                assert self.peek() == "{"
                depth, j = 0, self.i
                while True:                     # to the matching brace: \text{\emph{i.e.}} holds a group
                    depth += {"{": 1, "}": -1}.get(self.s[j], 0)
                    if depth == 0:
                        break
                    j += 1
                t = self.s[self.i + 1:j]
                self.i = j + 1
                return [("text", t)]
            if name == "mathrm":
                return [("rm", self.group())]
            if name == "bar":
                return [("bar", self.group())]
            if name in ("left", "right"):
                self.skip()
                d = self.peek()
                if d == "\\":
                    self.i += 2
                    d = self.s[self.i - 1]
                else:
                    self.i += 1
                return [("big", d, name)]
            if name in ("div", "pm"):
                return [("op", SYMBOLS[name])]
            if name in GREEK:
                return [("greek", GREEK[name])]
            if name in SYMBOLS:
                return [("sym", SYMBOLS[name])]
            raise ValueError(f"unknown command \\{name}")
        self.i += 1
        if c == " ":
            return [("space",)]
        if c in OPS:
            return [("op", c)]
        if c.isalpha() and c.islower() and c.isascii():
            return [("var", c)]
        if c == "'":
            return [("char", "′")]
        return [("char", c)]

    def seq(self, end=""):
        out = []
        while self.i < len(self.s) and self.peek() != end:
            c = self.peek()
            if c in "_^":
                self.i += 1
                arg = self.group()
                base = out.pop() if out else ("char", "")
                out.append(("sub" if c == "_" else "sup", base, arg))
                continue
            if c == "{":
                self.i += 1
                inner = self.seq("}")
                self.i += 1
                out.extend(inner)
                continue
            out.extend(self.atom())
        return out


def to_html(nodes):
    out = []
    for i, n in enumerate(nodes):
        k = n[0]
        if k == "var":
            out.append(f"<i>{n[1]}</i>")
        elif k in ("char", "greek", "sym"):
            out.append(_html.escape(n[1], quote=False))
        elif k == "space":
            pass
        elif k == "op":
            prev = next((m for m in reversed(nodes[:i]) if m[0] != "space"), None)
            unary = n[1] == "-" and (prev is None or prev[0] == "op" or (prev[0] == "big" and prev[2] == "left"))
            out.append(OPS[n[1]] if unary else f"\u202f{OPS[n[1]]}\u202f")
        elif k == "text":
            t = re.sub(r"\\emph\{([^}]*)\}", r"<i>\1</i>", _html.escape(n[1], quote=False))
            out.append(f'<span class="mtext">{t}</span>')
        elif k == "rm":
            out.append("".join(to_html([("char", m[1]) if m[0] == "var" else m]) for m in n[1]))
        elif k == "bar":
            out.append(f'<span class="bar">{to_html(n[1])}</span>')
        elif k == "big":
            out.append(f'<span class="big">{_html.escape(n[1], quote=False)}</span>')
        elif k == "frac":
            out.append(f'<span class="frac"><span class="num">{to_html(n[1])}</span>'
                       f'<span class="den">{to_html(n[2])}</span></span>')
        elif k == "sqrt":
            tall = " tall" if any(m[0] == "frac" for m in n[1]) else ""     # a fraction under the root: a taller sign
            out.append(f'<span class="sqrt{tall}"><span class="radix">√</span><span class="radicand">{to_html(n[1])}</span></span>')
        elif k in ("sub", "sup"):
            out.append(to_html([n[1]]) + f"<{k}>{to_html(n[2])}</{k}>")
    return "".join(out)


def to_plain(nodes):
    out = []
    for n in nodes:
        k = n[0]
        if k in ("var", "char", "greek", "sym"):
            out.append(n[1])
        elif k == "space":
            pass
        elif k == "op":
            out.append(f" {'−' if n[1] == '-' else n[1]} ")
        elif k == "text":
            out.append(" " + re.sub(r"\\emph\{([^}]*)\}", r"\1", n[1]) + " ")
        elif k == "rm":
            out.append(to_plain(n[1]))
        elif k == "bar":
            out.append(to_plain(n[1]) + "\u0304")
        elif k == "big":
            out.append(n[1])
        elif k == "frac":
            a, b = to_plain(n[1]), to_plain(n[2])
            wrap = lambda t: t if re.fullmatch(r"[\w′²³⁻¹]+", t) else f"({t})"   # noqa: E731
            out.append(f"{wrap(a)}/{wrap(b)}")
        elif k == "sqrt":
            out.append(f"√({to_plain(n[1])})")
        elif k == "sub":
            out.append(to_plain([n[1]]) + "_" + to_plain(n[2]).strip())
        elif k == "sup":
            out.append(to_plain([n[1]]) + "^" + to_plain(n[2]).strip())
    return re.sub(r"\s+", " ", "".join(out)).strip()


def parse(src):
    p = Parser(src)
    nodes = p.seq()
    if p.i != len(src):
        raise ValueError(f"unbalanced braces in {src!r}")
    return nodes


def html(src):
    return to_html(parse(src))


def plain(src):
    return to_plain(parse(src))


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(html(a))
        print(plain(a))
