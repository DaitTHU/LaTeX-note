"""Conservative size checks for visible math delimiters and mathdef.tex commands."""

import re


# Keep control words intact. A sizing prefix and its delimiter form one token.
TOKEN = re.compile(
    r"\\(?P<size>left|right|[bB]igg?[lr]?)(?![a-zA-Z])\s*(?P<symbol>\\[a-zA-Z]+|\\.|\S)"
    r"|\\[a-zA-Z]+|\\.|\S"
)
PAIRS = {
    "(": ")", "[": "]", r"\{": r"\}", r"\langle": r"\rangle",
    r"\lvert": r"\rvert", r"\lVert": r"\rVert", r"\lfloor": r"\rfloor",
    r"\lceil": r"\rceil", r"\lbrace": r"\rbrace", r"\lbrack": r"\rbrack",
    r"\lparen": r"\rparen",
}
BARS = {"|", r"\vert", r"\Vert", r"\|"}
MACRO = re.compile(
    r"\\(?P<size>[bB]igg?)?(?P<name>abs|norm|ave|eval|ceil|floor|bra|ket|inp|set|braket|"
    r"ketbra|brkt|ktbr|mel)|\\(?P<bracket_size>[bB]igg?)[pbB]"
)
ARGUMENTS = {"inp": 2, "set": 2, "braket": 2, "ketbra": 2, "brkt": 2, "ktbr": 2, "mel": 3}
FRACTIONS = {r"\frac", r"\dfrac", r"\tfrac", r"\fracdisp", r"\binom", r"\dbinom", r"\tbinom"}
TALL = re.compile(
    r"\\(?:frac|fracdisp|binom|dd|dv|pp|pv|pw|sum|prod|coprod|bigcup|bigcap|bigoplus|"
    r"bigotimes|bigvee|bigwedge|intR|intRplus|i{1,4}nt|oint)"
)
LIMITS = {r"\lim", r"\liminf", r"\limsup", r"\max", r"\min", r"\sup", r"\inf",
          r"\argmax", r"\argmin"}
STYLES = {r"\displaystyle", r"\textstyle", r"\scriptstyle", r"\scriptscriptstyle"}
ATOM = re.compile(
    r"[A-Za-z0-9]|\\(?:alpha|beta|gamma|delta|epsilon|theta|lambda|mu|nu|pi|rho|sigma|"
    r"tau|phi|chi|psi|omega)"
)


def tall_inline(formula: str):
    """Require a plausible height source on a line measured as stretched."""
    if re.search(r"\\begin\{(?:[pbBvV]?matrix|cases|aligned|array)\}", formula):
        return True
    for token in re.finditer(r"\\[a-zA-Z]+", formula):
        word = token[0]
        if word in FRACTIONS or word in (r"\sqrt", r"\pvat") or TALL.fullmatch(word):
            return True
        if word in LIMITS and formula[token.end():].lstrip().startswith("_"):
            return True
    return False


def delimiter_issues(formula: str):
    """Yield (source offset, message) in the original, unstripped formula."""
    if not re.search(r"\\[a-zA-Z]+", formula):
        return
    tokens = list(TOKEN.finditer(formula))
    issues = []

    def check(start, end, size, tall, name=None):
        opening = tokens[start]
        atom = start + 1
        if name and tokens[atom][0] == "{":
            atom += 1
            end -= 1
        if tall and size in ("", "big"):
            hint = r"\Big" + name if name else r"\Bigl、\Bigr"
            issues.append((opening.start(), f"括号内含 {tall}，请检查尺寸，可用 {hint}"))
        elif (size in ("Big", "bigg", "Bigg") and end == atom + 1
              and ATOM.fullmatch(tokens[atom][0])):
            issues.append((opening.start(), "较大括号只包围单个符号，请检查是否可用普通尺寸"))

    def group(i, display, automatic=False):
        """Remember the first tall command inside each pair, scoped by TeX braces."""
        initial_style = display
        pairs = []
        tall = None
        while i < len(tokens):
            start = i
            token = tokens[i]
            word = token[0]
            i += 1
            if word == "}" or (automatic and token["size"] == "right"):
                break
            # A \left ... \right group may have asymmetric or invisible
            # sides. Allow its contents to set a local math style.
            if token["size"] == "left":
                i, found = group(i, display, automatic=True)
                tall = tall or found
                continue
            if word in ("&", r"\\"):
                display = initial_style
                continue
            if word in STYLES:
                display = word == r"\displaystyle"
                continue
            limits = word in LIMITS and i < len(tokens) and tokens[i][0] == "_"
            if word in (r"\dfrac", r"\dbinom") or (display and (TALL.fullmatch(word) or limits)):
                tall = tall or word

            macro = MACRO.fullmatch(word)
            if macro or word in FRACTIONS:
                # Fractions reduce the style of their operands. Grouped
                # arguments may still request an explicit display style.
                name = macro["name"] if macro else None
                count = ARGUMENTS.get(name, 1) if macro else 2
                inside = None
                for _ in range(count):
                    if i < len(tokens) and tokens[i][0] == "{":
                        i, found = group(i + 1, display and bool(macro))
                        inside = inside or found
                    elif i < len(tokens) and ATOM.fullmatch(tokens[i][0]):
                        i += 1
                    else:
                        break
                else:
                    if macro:
                        size = macro["size"] or macro["bracket_size"] or ""
                        check(start, i, size, inside, name or word[-1])
                tall = tall or inside
                continue
            if word == "{":
                scripted = start and tokens[start - 1][0] in ("^", "_")
                i, found = group(i, display and not scripted)
                tall = tall or found
                continue

            prefix = token["size"] or ""
            symbol = token["symbol"] or word
            size = prefix.rstrip("lr")
            if symbol in PAIRS or (symbol in BARS and prefix.endswith("l")):
                pairs.append((start, PAIRS.get(symbol, symbol), size, tall))
                tall = None
            elif pairs and (symbol == pairs[-1][1] or (symbol in ")]" and pairs[-1][1] in ")]")):
                left, _, other, outer = pairs.pop()
                if size != other:
                    issues.append((tokens[left].start(), "左右括号尺寸不一致，请核对两侧的大小命令"))
                else:
                    check(left, start, size, tall)
                tall = outer or tall
        return i, tall

    group(0, True)
    yield from sorted(issues)
