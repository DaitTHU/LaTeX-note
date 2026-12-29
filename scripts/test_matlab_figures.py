"""Incremental build tests with a disposable checkout and no MATLAB dependency."""

import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from . import cache_matlab_figures as figures
else:
    import cache_matlab_figures as figures


class FigureTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "checkout"
        self.output = self.root / "Demo Course/figures"
        self.src = self.output / "matlab"
        (self.src / "inputs").mkdir(parents=True)
        self.shared = self.root / figures.COMMON
        self.shared.mkdir(parents=True)
        (self.root / figures.CATALOG).write_text(
            "course,script,outputs,inputs\n"
            "Demo Course,first,a.pdf|b.pdf,inputs/data.csv\n"
            "Demo Course,second,c.png,\n")
        (self.shared / "build_figures.m").write_text("% Example: first\n")
        (self.shared / "common.m").write_text("another()\n")
        (self.shared / "another.m").write_text("1\n")
        (self.src / "first.m").write_text("common()\n")
        (self.src / "second.m").write_text("plot(1)\n")
        (self.src / "inputs/data.csv").write_text("1\n")
        self.drawn = []

    def render(self, work, log):
        command = (work / "run_pending.m").read_text()
        for job in figures.jobs_for(self.root, ["Demo Course"]):
            if f'"{job.key}"' not in command:
                continue
            self.drawn.append(job.script)
            for output in job.outputs:
                (work / job.directory / output).write_text(job.script)

    def build(self, **kwargs):
        self.drawn.clear()
        with redirect_stdout(io.StringIO()) as log, patch.object(figures, "render", self.render):
            figures.prepare(["Demo Course"], root=self.root, **kwargs)
        return log.getvalue()

    def test_dependencies(self):
        self.build()
        self.assertEqual(self.drawn, ["first", "second"])
        (self.src / "second.m").touch()
        (self.root / "Demo Course/note.tex").write_text("revision")
        self.assertEqual(self.build(plan=True), "")
        self.build()
        self.assertFalse(self.drawn)
        for path in (self.src / "first.m", self.shared / "another.m", self.src / "inputs/data.csv"):
            path.write_text(path.read_text() + "\n")
            self.assertIn(path.name, self.build(plan=True))
            self.assertFalse(self.drawn)
            self.build()
            self.assertEqual(self.drawn, ["first"])
        self.build(force=True)
        self.assertEqual(self.drawn, ["first", "second"])

    def test_multi_output(self):
        self.build()
        (self.output / "b.pdf").unlink()
        self.assertIn("missing output: b.pdf", self.build())
        self.assertEqual(self.drawn, ["first"])
        (self.output / "c.png").write_text("corrupted")
        self.assertIn("changed output: c.png", self.build())
        self.assertEqual(self.drawn, ["second"])

    def test_failed_batch(self):
        self.build()
        (self.src / "first.m").write_text("updated")
        state = (self.output / figures.STATE).read_bytes()

        def incomplete(work, log):
            (work / "Demo Course/figures/a.pdf").write_text("new")

        self.render = incomplete
        with self.assertRaisesRegex(RuntimeError, "first.m did not generate b.pdf"):
            self.build()
        self.assertEqual((self.output / "a.pdf").read_text(), "first")
        self.assertEqual((self.output / figures.STATE).read_bytes(), state)
        self.assertIn("changed input", self.build(plan=True))

    def test_ci_restore(self):
        cache = self.root.parent / "cache"
        self.build(cache=cache)
        (self.output / "a.pdf").unlink()
        self.assertEqual(self.build(cache=cache, plan=True), "")
        self.assertFalse((self.output / "a.pdf").exists())
        self.build(cache=cache)
        self.assertFalse(self.drawn)
        self.assertEqual((self.output / "a.pdf").read_text(), "first")
        (cache / "Demo Course/c.png").write_text("bad")
        self.build(cache=cache)
        self.assertEqual(self.drawn, ["second"])

    def test_staged_ci_build(self):
        stage = self.root.parent / "staging"
        self.build(stage=stage, plan=True)
        self.render(stage, None)
        self.assertEqual(self.drawn, ["first", "second"])
        self.build(stage=stage)
        self.assertFalse(self.drawn)
        self.assertEqual(self.build(plan=True), "")
        (self.src / "second.m").write_text("plot(2)")
        with self.assertRaisesRegex(RuntimeError, "input changed"):
            self.build(stage=stage)

    def test_bad_destination(self):
        (self.output / "a.pdf").symlink_to(self.src / "first.m")
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.build()
