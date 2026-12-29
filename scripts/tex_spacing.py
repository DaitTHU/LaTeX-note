"""Locate handwritten math in the notes, preserving the TeX source positions."""

import re
from collections.abc import Iterator
from dataclasses import dataclass


_TOKEN = re.compile(
    r"\\(?:begin|end)\{(?:(?P<skip>verbatim\*?|Verbatim|lstlisting|minted|comment|"
    r"tikzpicture|tikzcd|pgfpicture)|(?P<math>math|displaymath|"
    r"(?:equation|align|alignat|gather|multline|eqnarray|flalign)\*?))\}"
    r"|\\verb\*?(?P<sep>[^a-zA-Z\s]).*?(?P=sep)"
    # TikZ paths can also occur in macro definitions outside tikzpicture.
    r"|\\(?:tikz|draw|path|filldraw|node)\b[^;]*;?"
    r"|\\.|%|\$\$?"
)
_MATH = {"$": "$", "$$": "$$", r"\(": r"\)", r"\[": r"\]"}
_PAREN = re.compile(r"(?<!\\)[)）](?:[ \t]*\})*$")
_EXTRA_SPACE = re.compile(r"(?<!\\)\\,\s*(\\(?:d|e|vd|uvec|exp|tr)(?![A-Za-z]))|(?<!\\)\\!")


@dataclass(frozen=True)
class Formula:
    line: int
    column: int
    opener: str
    body: str
    missing_space: bool

    @property
    def inline(self):
        return self.opener in ("$", r"\(", r"\begin{math}")

    def position(self, offset):
        """Convert a body offset to a one-based source location."""
        prefix = self.body[:offset]
        if "\n" in prefix:
            return self.line + prefix.count("\n"), offset - prefix.rfind("\n")
        return self.line, self.column + len(self.opener) + offset


def formulas(text: str) -> Iterator[Formula]:
    """Extract complete formulas. Strip comment text without joining source lines."""
    closing = skip = None
    for number, line in enumerate(text.splitlines(), 1):
        cursor = 0
        for match in _TOKEN.finditer(line):
            token = match[0]
            if skip:
                if token == skip:
                    skip = None
            elif token == "%":
                line = line[:match.start()]
                break
            elif closing:
                if token == closing:
                    parts.append(line[cursor:match.start()])
                    yield Formula(start, column, opener, "\n".join(parts), missing)
                    closing = None
            elif match["skip"] and token.startswith(r"\begin"):
                skip = r"\end{" + match["skip"] + "}"
            elif token in _MATH or (match["math"] and token.startswith(r"\begin")):
                opener = token
                closing = _MATH.get(token) or r"\end{" + match["math"] + "}"
                start, column, cursor = number, match.start() + 1, match.end()
                missing = token in ("$", r"\(") and bool(_PAREN.search(line, 0, match.start()))
                parts = []
        if closing:
            parts.append(line[cursor:])


def missing_spaces(text: str) -> Iterator[tuple[int, int]]:
    for formula in formulas(text):
        if formula.missing_space:
            yield formula.line, formula.column


def spacing_issues(body):
    """Check explicit math spaces, including those immediately before a line break."""
    for match in _EXTRA_SPACE.finditer(body):
        if match[1]:
            # A comma may be separating arguments, with a deliberate thin space.
            if not body[:match.start()].rstrip().endswith((",", ";")):
                yield match.start(), rf"{match[1]} 已处理间距，请检查前面重复的 \,"
        elif not body[:match.start()].endswith(r"\mathop{}"):
            yield match.start(), r"请检查正文公式中的负间距 \!"
