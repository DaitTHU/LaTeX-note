"""Regression fixtures for XeLaTeX page and source diagnostics."""

import gzip
import io
import os
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

if __package__:
    from . import build_notes, check_layout
else:
    import build_notes
    import check_layout

SP = check_layout.SP


def page(line, *rows, margin=13):
    """A 600 pt body with a page header and footer outside it."""
    data = [f"[2,{line}:{margin*SP},{(margin+600)*SP}:{400*SP},{600*SP},0"]
    for n, top, bottom in [(1, -30, -20), *rows, (1, 620, 630)]:
        data.append(f"(2,{n}:{margin*SP},{(margin+bottom)*SP}:{400*SP},{(bottom-top)*SP},0\n)")
    return "\n".join(data) + "\n]\n"


class LayoutTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "Test Course/T.tex"
        self.chapter = self.source.parent / "chapters/test.tex"
        self.chapter.parent.mkdir(parents=True)
        self.source.write_text(r"\input{chapters/test}", encoding="utf-8")
        self.chapter.write_text(
            "\\subsectionstar{小节}\n正文\n\\FloatBarrier\n"
            "\\paragraph{词头}\n\\begin{notecaptionblock}\n", encoding="utf-8")

    def run_check(self, *sheets, aux=""):
        self.source.with_suffix(".aux").write_text(aux, encoding="utf-8")
        with gzip.open(self.source.with_suffix(".synctex.gz"), "wt", encoding="utf-8") as f:
            f.write(f"Input:1:{self.source}\nInput:2:./chapters/test.tex\nContent:\n")
            for i, data in enumerate(sheets, 1):
                f.write(f"{{{i}\n{data}}}{i}\n")
        return check_layout.inspect(self.source)

    def test_barrier_gap_before_footnote(self):
        # A generous page-end allowance must not hide an internal gap.
        warnings = self.run_check("", page(3, (2, 0, 350), (2, 590, 600)),
                                  page(2, (2, 0, 100)), aux=r"\HyPL@Entry{1<</S/D>>}")
        self.assertEqual(len(warnings), 1)
        item = warnings[0]
        self.assertEqual((item.path, item.line), (self.chapter.relative_to(self.root), 3))
        self.assertIn("第 1 页（PDF 第 2 页）", item.message)
        self.assertIn("40%", item.message)
        self.assertIn(r"\FloatBarrier", item.message)
        with patch.dict(os.environ, GITHUB_ACTIONS="true"), redirect_stdout(io.StringIO()) as stream:
            item.show()
        self.assertIn("::warning file=Test Course/chapters/test.tex,line=3,col=1::", stream.getvalue())
        self.assertIn("40%25", stream.getvalue())

    def test_front_part_chapter_end_and_nested_figure(self):
        aux = r"""\HyPL@Entry{0<</S/D>>}
\HyPL@Entry{1<</S/r>>}
\HyPL@Entry{2<</S/D>>}
\contentsline {part}{第一部分}{1}{part.1}
\contentsline {chapter}{\numberline {第一章}标题}{3}{chapter.1}"""
        warnings = self.run_check("", "", page(2, (2, 300, 310)),
                                  page(2, (2, 0, 100), (2, 590, 600)),
                                  page(2, (2, 0, 560), (2, 100, 110), (2, 560, 570)),
                                  page(2, (2, 0, 10)), aux=aux)
        self.assertEqual(warnings, [])

    def test_orphan_and_paragraph_attached_to_table(self):
        warnings = self.run_check(page(3, (2, 0, 490), (1, 500, 510), margin=-1),
                                  page(2, (2, 0, 495), (5, 510, 520)),
                                  page(2, (5, 0, 400)))
        self.assertEqual([w.line for w in warnings], [1, 4])
        self.assertTrue(all("页底标题" in w.message for w in warnings))

    def test_heading_tag_on_preceding_paragraph(self):
        warnings = self.run_check(page(1, (2, 0, 500), (1, 520, 530)),
                                  page(2, (1, 0, 12), (2, 30, 40)))
        self.assertEqual(warnings, [])

    def test_multiple_formulas_across_page_break(self):
        self.chapter.write_text("(a)$x$ (b)$y$", encoding="utf-8")
        marks = "$2,1:1,2\n$2,1:1,3\n"
        sheet = page(1, (1, 0, 550)) + marks
        warnings = self.run_check(sheet, sheet)
        self.assertEqual([w.column for w in warnings], [4, 11])
        for i, warning in enumerate(warnings, 1):
            self.assertIn(f"PDF 第 {i} 页", warning.message)

    def test_missing_geometry_does_not_hide_source_diagnostics(self):
        self.chapter.write_text("(a)$x$", encoding="utf-8")
        warnings = self.run_check("", page(1, (1, 0, 40)))
        self.assertEqual(len(warnings), 2)
        self.assertIn("无法识别版心", warnings[0].message)
        self.assertIn("PDF 第 2 页", warnings[1].message)
        self.assertIn("空格", warnings[1].message)

    def test_line_skip_and_formula_location(self):
        # The hbox points at the paragraph end. Only the marks identify the
        # formula, which may be the second of two on different printed lines.
        self.chapter.write_text(r"取 $x$ 和 $\intRplus f(t)\d t$。" + "\n段末", encoding="utf-8")
        def sheet(extra):
            text = page(2, (2, 0, 8), (2, 16, 24), (2, 32, 40),
                        (2, 40 + extra, 60))
            return text + "".join(f"$2,1:0,{(13+y)*SP}\n" for y in (8, 8, 60, 60))
        item, = self.run_check(sheet(1))
        self.assertEqual((item.line, item.column), (1, 9))
        self.assertIn("20.00 pt", item.message)
        self.assertIn("16.00 pt", item.message)
        self.assertEqual(self.run_check(sheet(4)), [])  # deliberate vertical space
        self.chapter.write_text(r"取 $x$ 和 $\lambda_{\max}$。" + "\n段末", encoding="utf-8")
        self.assertEqual(self.run_check(sheet(1)), [])

    def test_multiline_display_on_its_actual_page(self):
        self.chapter.write_text(r"""\begin{equation}
  S = \abs{\frac1T - \frac1{T_\earth}}
\end{equation}""", encoding="utf-8")
        item, = self.run_check(page(1, (1, 0, 560)), page(3, (3, 0, 50)) + "k2,2:1,2:0\n")
        self.assertEqual((item.line, item.column), (2, 7))
        self.assertIn("PDF 第 2 页", item.message)
        self.assertIn(r"\Bigabs", item.message)

    def test_run_in_heading_before_box(self):
        self.chapter.write_text("\\paragraph{模型}\n% note\n\\begin{theorem}\n{假设}{}", encoding="utf-8")
        item, = self.run_check(page(4, (4, 100, 180)))
        self.assertEqual(item.line, 1)
        self.assertIn("PDF 第 1 页", item.message)
        self.assertIn(r"\paragraph", item.message)

    def test_non_object_cache_manifest_is_a_miss(self):
        entry = self.root / "T.zip"
        with ZipFile(entry, "w") as archive:
            archive.writestr("manifest.json", "[]")
        self.assertFalse(build_notes.restore(self.source, entry, [self.source.with_suffix(".pdf")]))

    def test_cached_volume_still_checked(self):
        self.run_check(page(1, (1, 480, 500), (2, 0, 470)))
        self.source.with_suffix(".pdf").write_bytes(b"PDF")
        self.source.with_suffix(".fls").write_text("INPUT T.tex\n", encoding="utf-8")
        outputs = [self.source.with_suffix(ext) for ext in (".pdf", ".aux", ".synctex.gz")]
        cache = self.root / "cache"
        with patch.object(build_notes, "ROOT", self.root), \
             patch.object(build_notes, "__file__", str(self.root / "build_notes.py")), \
             patch.dict(build_notes.NOTES, T="Test Course"), \
             patch("sys.argv", ["build_notes.py", "T", "--cache-dir", str(cache)]), \
             patch.object(build_notes.shutil, "which", return_value="fake"), \
             patch.object(build_notes.cache_matlab_figures, "prepare"), \
             patch.object(build_notes.subprocess, "run", side_effect=AssertionError), \
             redirect_stdout(io.StringIO()) as stream:
            Path(build_notes.__file__).touch()
            build_notes.save(self.source, cache / "Test Course/T.zip", outputs)
            for output in outputs:
                output.unlink()
            build_notes.main()
        self.assertIn("Reused Test Course/T.tex", stream.getvalue())
        self.assertIn("页底标题", stream.getvalue())
        self.assertTrue(all(output.is_file() for output in outputs))
