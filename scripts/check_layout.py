"""Report layout risks using the XeLaTeX run's SyncTeX boxes and page labels."""

import gzip
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import chain
from pathlib import Path

if __package__:
    from .math_delimiters import delimiter_issues, tall_inline
    from .tex_spacing import formulas, spacing_issues
else:
    from math_delimiters import delimiter_issues, tall_inline
    from tex_spacing import formulas, spacing_issues


# thunote uses one centered text block on A4. SyncTeX records positions in
# scaled points from TeX's origin. Keep those units throughout, even for QM's
# narrower margins, and compare gaps to the actual height of the text block.
GAP = 0.30
SP = 65536
BOX = re.compile(rb"^([\[(])(\d+),(\d+):(-?\d+),(-?\d+):(-?\d+),(-?\d+),(-?\d+)", re.M)
MATH_MARK = re.compile(rb"^\$(\d+),(\d+):-?\d+,(-?\d+)", re.M)
HEADING = re.compile(r"\s*\\(?:sub){0,2}section(?:star|\*)?\s*[\[{]")
PARAGRAPH = re.compile(r"\s*\\paragraph\{[^{}]+\}\s*(?:%.*)?$")
BLOCK = re.compile(r"\s*\\begin\{(notecaptionblock|definition|example|theorem|postulate|method|law|model)\*?\}")
STRUCTURE = re.compile(r"\s*\\(?:(?:part|chapter)\b|end\{document\})")
BREAK = re.compile(r"\\(?:FloatBarrier|clearpage|newpage|pagebreak|[Nn]eedspace)\b")


@dataclass(frozen=True)
class Finding:
    path: Path
    line: int
    column: int
    message: str

    def show(self):
        if os.environ.get("GITHUB_ACTIONS") == "true":
            path = self.path.as_posix().replace("%", "%25").replace(",", "%2C").replace(":", "%3A")
            print(f"::warning file={path},line={self.line},col={self.column}::"
                  + self.message.replace("%", "%25"))
        else:
            print(f"{self.path}:{self.line}:{self.column}: warning: {self.message}")


@dataclass(frozen=True)
class Box:
    key: tuple[int, int]  # SyncTeX input tag and source line
    top: int
    bottom: int
    width: int
    left: int
    baseline: int


def page_boxes(data):
    """Extract the text area and occupied vertical intervals, excluding headers and footers."""
    body = None
    rows = []
    for match in BOX.finditer(data):
        kind, *values = match.groups()
        tag, line, x, y, width, height, depth = map(int, values)
        if kind == b"[":
            # In the centered body vbox the top and left margins are equal.
            # The enclosing shipout boxes also include the footer.
            if body is None and x != 0 and height > 450 * SP and abs(y - height - x) < SP:
                body = Box((tag, line), y - height, y, width, x, y)
        elif (body and width > 0 and height + depth > 0
              and y - height < body.bottom and y + depth > body.top):
            rows.append(Box((tag, line), y - height, y + depth, width, x, y))
    return body, rows


def line_distances(body, rows):
    """Compare lines sharing a left margin and measure, including those in theorem boxes."""
    previous = {}
    for row in rows:
        if row.width < .70 * body.width or not 5 * SP < row.baseline - row.top < 45 * SP:
            continue
        key = row.left, row.width
        above = previous.get(key)
        previous[key] = row
        if above and row.baseline > above.baseline:
            yield row.baseline - above.baseline, above, row


def largest_gap(body, rows, chapter_end):
    """Merge overlapping hboxes (including graphics, formulas and nested boxes)."""
    end = body.top
    size = 0
    previous = location = None
    for row in sorted(rows, key=lambda r: r.top) + [None]:
        start = row.top if row else body.bottom
        # A chapter can end early with just a footnote at the bottom.
        if chapter_end and start >= body.bottom - .10 * (body.bottom - body.top):
            break
        if start - end > size:
            size = start - end
            location = previous or row or body
        if row and row.bottom > end:
            end = row.bottom
            previous = row
    return size / (body.bottom - body.top), location


def page_numbers(aux):
    # hyperref's last decimal numbering run begins after the front matter.
    offsets = re.findall(r"^\\HyPL@Entry\{(\d+)<</S/D", aux, re.M)
    offset = int(offsets[-1]) if offsets else 0
    starts = re.findall(r"\\contentsline\s*\{(chapter|part)\}.*\}\{(\d+)\}\{[^{}]*\}", aux)
    return (offset, {offset + int(n) for _, n in starts},
            {offset + int(n) for kind, n in starts if kind == "part"})


def source_files(source, sync):
    """Read only this volume's actual TeX inputs, never system files or generated data."""
    for tag, name in re.findall(rb"^Input:(\d+):(.+)", sync, re.M):
        path = (source.parent / os.fsdecode(name)).resolve()
        if path.suffix == ".tex" and path.is_relative_to(source.parent):
            if "generated" not in path.relative_to(source.parent).parts:
                yield int(tag), path, path.read_text(encoding="utf-8")


def index_sources(source, sync):
    files, lines, math, headings, blocked = {}, {}, [], {}, {}
    for tag, path, text in source_files(source, sync):
        files[tag] = path.relative_to(source.parent.parent)
        previous = None
        for i, line in enumerate(text.splitlines(), 1):
            lines[tag, i] = line
            if HEADING.match(line):
                headings[tag, i] = (tag, i)
            # A run-in title immediately before a block is typeset on
            # the block's source line. Ordinary inline titles need no check.
            block = BLOCK.match(line)
            if previous and block and PARAGRAPH.match(lines[previous]):
                headings[tag, i] = previous
                if block[1] != "notecaptionblock":
                    blocked[previous] = (tag, i)
            if line.strip() and not line.lstrip().startswith("%"):
                previous = (tag, i)
        math.extend((tag, formula) for formula in formulas(text))
    return files, lines, math, headings, blocked


def page_label(pages, offset):
    if not pages:
        return "页码未定位"
    nums = "、".join(str(p) for p in pages)
    where = f"PDF 第 {nums} 页"
    if min(pages) > offset:
        printed = "、".join(str(p - offset) for p in pages)
        where = f"第 {printed} 页（{where}）"
    return where


def source_pages(pages, tag, line):
    # A display can leave only kern/glue records on its inner source lines.
    record = re.compile(rb"^[xkg(]" + f"{tag},{line}:".encode(), re.M)
    return [i for i, data in enumerate(pages, 1) if record.search(data)]


def formula_marks(formula, line, marks):
    """Follow a formula even when one source line spans several PDF lines."""
    if len(marks) > 2:
        delimiters = [m.start() + 1 for m in re.finditer(r"(?<!\\)\$|\\[()]", line)]
        if len(marks) == len(delimiters) and formula.column in delimiters:
            start = delimiters.index(formula.column)
            return marks[start:start+2]
    return marks


def check_formulas(math, lines, marks, pages, stretched, warn):
    for tag, formula in math:
        start = tag, formula.line
        positions = formula_marks(formula, lines[start], marks.get(start, [])) if formula.inline else []
        if formula.missing_space:
            hits = sorted({p for p, _ in positions}) or source_pages(pages, *start)
            warn(start, hits, "右括号与行内公式之间缺少空格", formula.column)
        if positions and stretched and tall_inline(formula.body):
            # Report the largest increase once, even if both adjacent gaps grew.
            affected = [pos for pos in positions if pos in stretched]
            if affected:
                page, _ = max(affected, key=stretched.get)
                gap, normal = max(stretched.pop(pos) for pos in set(affected))
                warn(start, [page], f"行内公式附近的基线间距为 {gap:.2f} pt，常规为 {normal:.2f} pt",
                     formula.column)
        issues = chain(spacing_issues(formula.body), delimiter_issues(formula.body))
        for offset, message in issues:
            line, column = formula.position(offset)
            hits = sorted({p for p, _ in positions}) or source_pages(pages, tag, line)
            if not hits:
                hits = source_pages(pages, tag, formula.line + formula.body.count("\n"))
            warn((tag, line), hits, message, column)


def stretched_rows(distances, tight):
    # In normal paragraphs TeX keeps a fixed baseline skip. When the boxes
    # would collide it instead leaves exactly \lineskip (1 pt in thunote).
    if not distances:
        return {}
    normal, count = distances.most_common(1)[0]
    if count < 2:
        return {}
    stretched = {}
    for page, distance, above, below in tight:
        if distance < normal * 1.10:
            continue
        # An unusually deep upper line or high lower line may be responsible.
        for row, extent, minimum in ((above, above.bottom - above.baseline, .30),
                                     (below, below.baseline - below.top, .65)):
            if extent > normal * minimum:
                key = page, row.baseline
                stretched[key] = max(stretched.get(key, 0), distance)
    return {key: (gap / SP, normal / SP) for key, gap in stretched.items()}


def inspect(source):
    source = source.resolve()
    aux = source.with_suffix(".aux").read_text(encoding="utf-8")
    offset, chapters, parts = page_numbers(aux)
    with gzip.open(source.with_suffix(".synctex.gz"), "rb") as stream:
        sync = stream.read()
    files, lines, math, headings, blocked = index_sources(source, sync)
    pages = sync.split(b"\n{")[1:]
    main = source.relative_to(source.parent.parent)
    if not pages or main not in files.values():
        raise ValueError(f"{source}: missing pages or source in SyncTeX")

    warnings = []

    def warn(key, pages, message, column=1):
        tag, line = key
        where = page_label(pages, offset)
        if key not in lines:
            line, message = 1, "源码未定位，" + message
        warnings.append(Finding(files.get(tag, main), line, column, f"{source.stem} {where}，{message}"))

    titles = {}
    unmeasured = []
    marks = defaultdict(list)
    distances, tight = Counter(), []
    for i, data in enumerate(pages, 1):
        for match in MATH_MARK.finditer(data):
            tag, line, baseline = map(int, match.groups())
            marks[tag, line].append((i, baseline))
        if i <= offset or i in parts:
            continue
        body, rows = page_boxes(data)
        if not body:
            unmeasured.append(i)
            continue
        # A chapter break can flush the final float onto its own sheet.
        end = i == len(pages) or i + 1 in chapters or STRUCTURE.match(lines.get(body.key, ""))
        fraction, edge = largest_gap(body, rows, end)
        if fraction >= GAP:
            key = edge.key
            message = f"连续留白约占版心高度的 {fraction:.0%}"
            # The shipout tag often points directly at the offending barrier.
            command = BREAK.search(lines.get(body.key, "").split("%")[0])
            if command:
                key = body.key
                message += f"，请检查 {command[0]}"
            else:
                message += "，请检查附近的图表和分页"
            warn(key if key in lines else body.key, [i], message)

        for distance, above, below in line_distances(body, rows):
            if 10 * SP <= distance <= 25 * SP:
                distances[distance] += 1
            if below.top - above.bottom == SP:
                tight.append((i, distance, above, below))

        last = max((row.bottom for row in rows), default=body.top)
        for row in rows:
            if row.width < .99 * body.width or row.key not in headings:
                continue
            # A preceding paragraph can acquire the following heading's source
            # line. Keep the last occurrence, including titles that wrap.
            key = headings[row.key]
            if key == row.key or row.bottom - row.top < 20 * SP:
                titles[key] = (i, row.bottom >= last - 2 * SP)
    if unmeasured:
        where = page_label(unmeasured[:5], offset)
        warnings.append(Finding(main, 1, 1, f"{source.stem} {where}，"
                                f"共 {len(unmeasured)} 页无法识别版心，未检查留白和孤立标题"))
    for key, (page, alone) in titles.items():
        if alone:
            warn(key, [page], f"页底标题后没有正文，{lines[key].strip()[:60]}")

    for key, block in blocked.items():
        if key in titles and titles[key][1]:
            continue
        # Multi-line theorem arguments may first appear on the title argument.
        hits = [titles[key][0]] if key in titles else source_pages(pages, *key)
        if not hits:
            hits = source_pages(pages, *block) or source_pages(pages, block[0], block[1] + 1)
        warn(key, hits, r"\paragraph 后直接接定理类框，请补引句或省去重复的行内标题")

    check_formulas(math, lines, marks, pages, stretched_rows(distances, tight), warn)
    return warnings


def check(source):
    warnings = inspect(source)
    for warning in warnings:
        warning.show()
    print(f"{source.stem} 排版检查，{len(warnings)} 处提示", flush=True)
