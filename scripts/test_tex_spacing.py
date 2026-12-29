"""Regression cases for inline formula spacing in the course notes."""

import unittest

if __package__:
    from .tex_spacing import formulas, missing_spaces, spacing_issues
else:
    from tex_spacing import formulas, missing_spaces, spacing_issues


class TeXSpacingTests(unittest.TestCase):
    def test_inline_and_display_positions(self):
        text = r"""正文 $f(x)$ 与 \(\xi\,\d s\)
\begin{align*}
  A &= B\,% 跨行 \!
       \tr M
\end{align*}
% \[\!x\]
\verb|$x\!$|
\begin{tikzpicture}\node {$x\!$};\end{tikzpicture}"""
        items = list(formulas(text))
        self.assertEqual([f.inline for f in items], [True, True, False])
        self.assertEqual([f.position(i) for f in items for i, _ in spacing_issues(f.body)],
                         [(1, text.index(r"\,") + 1), (3, 9)])

    def test_explicit_math_spacing(self):
        for name in ("d", "e", "vd", "uvec", "exp", "tr"):
            self.assertEqual(len(list(spacing_issues("x\\, \\" + name + " t"))), 1)
        for body in (r"x\,\dd{y}", r"x\,\electron", r"\mathop{}\!\mathrm{d}",
                     r"f(a,\,\exp x)", r"x\,\Delta y"):
            self.assertEqual(list(spacing_issues(body)), [])
        self.assertEqual([i for i, _ in spacing_issues(r"f\!(x)")], [1])

    def test_location_is_at_math_opener(self):
        text = "标题\n角（角度）$x$，(b)\\(y\\)"
        self.assertEqual(list(missing_spaces(text)), [(2, 6), (2, 13)])

    def test_space_belongs_outside_font_commands(self):
        for prefix in (r"\textbf{星（star）}", r"\textit{\emph{(a)}}", r"\emph{(b) }"):
            with self.subTest(prefix=prefix):
                self.assertEqual(list(missing_spaces(prefix + "$x$")), [(1, len(prefix) + 1)])
                self.assertEqual(list(missing_spaces(prefix + " $x$")), [])

    def test_closing_delimiters_and_displays(self):
        text = r"""(a) $f(x)$，\(\sin(x)\)，$g(
x)$
(b)$$f(x)$$，(c)\[g(x)\]
\begin{align*} f(x) &= \text{(b)$x$} \end{align*}
\(f(x)\)$g(x)$"""
        self.assertEqual(list(missing_spaces(text)), [])

    def test_comments_and_escapes(self):
        text = r"""(a)\$ % (b)$x$
\% (c)$z$ \\% (d)$x$
$x % $
+ f(t)$"""
        self.assertEqual(list(missing_spaces(text)), [(2, 7)])

    def test_literal_and_tikz_content(self):
        text = r"""\verb|(a)$x$| \verb*!(b)\(y\)!
\begin{verbatim}
(b)$not math
\end{verbatim}
\begin{tikzpicture}\node {(c)$x$};\end{tikzpicture}
\def\Mark{\draw ($($(A)!(B)$)!(C)$)}
(d)$x$"""
        self.assertEqual(list(missing_spaces(text)), [(7, 4)])
