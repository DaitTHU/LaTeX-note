"""Delimiter sizing in a single extracted math region."""

import unittest

if __package__:
    from .math_delimiters import delimiter_issues
else:
    from math_delimiters import delimiter_issues


class DelimiterTests(unittest.TestCase):
    def test_course_macros(self):
        for formula, suggestion in [
            (r"\abs{\frac1T - \frac1{T_\earth}}", r"\Bigabs"),
            (r"\bigeval{\pv{\Phi}{R}}_{z=0}", r"\Bigeval"),
            (r"\ave{\frac{v_r^2 + 12v_\perp^2}{r^4}}", r"\Bigave"),
            (r"\norm{\intR f(x)\d x}", r"\Bignorm"),
            (r"\bigp{A\otimes\sum_b B_b}", r"\Bigp"),
            (r"\mel{n}{\dv{\op H}{\eta}}{n}", r"\Bigmel"),
            (r"\set{x}{\lim_{n\to\infty} x_n = x}", r"\Bigset"),
        ]:
            with self.subTest(formula=formula):
                (offset, message), = delimiter_issues(formula)
                self.assertEqual(offset, 0)
                self.assertIn(suggestion, message)

    def test_nested_pairs_and_source_offsets(self):
        formula = "前缀\n  " + r"\Bigb{(\frac1x)} + \lvert \sum_i x_i \rvert"
        self.assertEqual([i for i, _ in delimiter_issues(formula)],
                         [formula.index("("), formula.index(r"\lvert")])
        formula = r"\left.\frac 1x\right|_0^1 + (\left[\frac12\right])"
        self.assertEqual([i for i, _ in delimiter_issues(formula)], [formula.index("(")])

    def test_explicit_sizes(self):
        for formula in (r"\Bigl(x\bigr)", r"\bigl\{x\Biggr\}", r"\Bigl|x\bigr|", r"\bigl(a,b\Bigr]"):
            with self.subTest(formula=formula):
                (_, message), = delimiter_issues(formula)
                self.assertIn("不一致", message)
        for formula in (r"\Biggp{x}", r"\Biggl[\theta\Biggr]", r"\biggabs{3}", r"\Bigabs x"):
            with self.subTest(formula=formula):
                (_, message), = delimiter_issues(formula)
                self.assertIn("单个符号", message)

    def test_local_styles_and_scripts(self):
        for formula in (r"\textstyle(\frac12)", r"\abs{x_{\frac12}}", r"(x^{\sum_i a_i})",
                        r"\frac{(\frac1x)}{y}", r"[\tfrac12]", r"(\max x)"):
            with self.subTest(formula=formula):
                self.assertEqual(list(delimiter_issues(formula)), [])
        for formula in (r"\textstyle(\dfrac12)", r"x_{\displaystyle(\frac12)}",
                        r"{\scriptstyle(\frac12)}+(\frac12)", r"\textstyle(\frac12)&(\frac12)",
                        r"\textstyle(\frac12)\\(\frac12)", r"\left(\textstyle\frac12\right)+(\frac12)"):
            with self.subTest(formula=formula):
                self.assertEqual([i for i, _ in delimiter_issues(formula)], [formula.rindex("(")])

    def test_adequate_and_ambiguous_sizes(self):
        for formula in (r"\Bigabs{\frac1T - \frac1{T_\earth}}", r"\Bigeval{\pv x y}",
                        r"\biggave{\frac{x^2}{y}}", r"\Bigl[\sum_k a_k\Bigr]",
                        r"\left(\frac1x\right]", r"\left.\frac1x\right|_0^1",
                        r"\Biggl(\intR \Bigl(\frac1x\Bigr)\d x\Biggr)",
                        r"\bigp{x}", r"\Bigket{\op H}", r"\abs{\partial_x}", r"\Bigmel a b c",
                        r"(a,b]", r"\p{(\intensity)}", r"(\fractional x)"):
            with self.subTest(formula=formula):
                self.assertEqual(list(delimiter_issues(formula)), [])
