"""Small Markdown masks shared by checks that must distinguish prose from examples."""

from __future__ import annotations

import re


BACKTICKS = re.compile(r"`+")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ATX_START = re.compile(r"^ {0,3}#{1,6}(?:[ \t]+|\r?$)")
INLINE_TOKEN = re.compile(r"<!--|`+")
INDENTED = re.compile(r"^(?: {4}| {0,3}\t)")


def _fence_marker(line: str) -> re.Match[str] | None:
    marker = FENCE.match(line)
    if marker and (marker.group(1)[0] == "~" or "`" not in marker.group(2)):
        return marker
    return None


def _inline_ends(text: str, *, block_boundaries: bool = False) -> dict[int, int]:
    """Index the nearest equal-length run, without searching every suffix.

    Pairing is paragraph-local. The block scanner additionally separates ATX,
    fence, and indented-code lines: inline syntax cannot consume block syntax.
    Each run and boundary is visited once in reverse source order. The forward
    consumer then skips an entire matched span, including any other run lengths.
    """
    runs = list(BACKTICKS.finditer(text))
    if not runs:
        return {}
    boundaries = []
    offset = 0
    for line in text.split("\n"):
        if not line.removesuffix("\r").strip(" \t"):
            boundaries.append(offset)
        elif block_boundaries and (ATX_START.match(line) or INDENTED.match(line)
                                   or _fence_marker(line)):
            boundaries.extend((offset, offset + len(line)))
        offset += len(line) + 1

    following = {}
    ends = {}
    for run in reversed(runs):
        while boundaries and boundaries[-1] >= run.end():
            boundaries.pop()
            following.clear()
        width = run.end() - run.start()
        if width in following:
            ends[run.start()] = following[width]
        following[width] = run.end()
    return ends


def _mask_ranges(text: str, ranges: list[tuple[int, int]], *, columns: bool) -> str:
    """Replace ordered, disjoint ranges while retaining every LF."""
    if not ranges:
        return text
    pieces = []
    position = 0
    for start, end in ranges:
        pieces.append(text[position:start])
        hidden = text[start:end]
        pieces.append("\n".join(" " * len(line) for line in hidden.split("\n"))
                      if columns else "\n" * hidden.count("\n"))
        position = end
    pieces.append(text[position:])
    return "".join(pieces)


def _regions(text: str) -> tuple[list[tuple[int, int]], list[tuple[int, int, int, int]]]:
    """Read comments and fences in source order, with inline/code precedence.

    Comment ranges include their delimiters. Fence entries hold the whole
    block range followed by the body range; all offsets address the original
    string. Physical lines are separated only by LF, never by Unicode prose
    characters such as U+2028. CRLF body normalization belongs to the caller.
    """
    comments = []
    fences = []
    inline_ends = _inline_ends(text, block_boundaries=True)
    comment_start = None
    fence = None
    inline_until = 0
    offset = 0
    for line in text.split("\n"):
        start, end = offset, offset + len(line)
        offset = end + 1
        marker = FENCE.match(line)
        if fence is not None:
            opening, body_start, delimiter = fence
            if (marker and marker.group(1)[0] == delimiter[0]
                    and len(marker.group(1)) >= len(delimiter)
                    and not marker.group(2).strip()):
                fences.append((opening, end, body_start, start))
                fence = None
            continue

        if comment_start is None and inline_until <= start:
            if _fence_marker(line):
                fence = (start, end + 1, marker.group(1))
                continue
            if INDENTED.match(line):
                continue

        position = max(start, inline_until)
        while position < end:
            if comment_start is not None:
                closing = text.find("-->", position, end)
                if closing == -1:
                    break
                position = closing + 3
                comments.append((comment_start, position))
                comment_start = None
            else:
                token = INLINE_TOKEN.search(text, position, end)
                if token is None:
                    break
                position = token.end()
                if token.group() == "<!--":
                    comment_start = token.start()
                elif token.start() in inline_ends:
                    position = inline_until = inline_ends[token.start()]

    if comment_start is not None:
        comments.append((comment_start, len(text)))
    if fence is not None:
        opening, body_start, _ = fence
        fences.append((opening, len(text), body_start, len(text)))
    return comments, fences


def without_inline_code(text: str) -> str:
    """Hide code spans without changing offsets or line positions."""
    ends = _inline_ends(text)
    ranges = []
    position = 0
    for run in BACKTICKS.finditer(text):
        if run.start() >= position and run.start() in ends:
            position = ends[run.start()]
            ranges.append((run.start(), position))
    return _mask_ranges(text, ranges, columns=True)


def without_fenced_examples(text: str) -> str:
    """Mask fenced examples while retaining source lines and HTML comments.

    A backtick fence cannot contain backticks in its info string. Four-space
    indentation is a separate code block, and fence-shaped text inside an HTML
    comment does not start a fenced block in the surrounding document.
    """
    if "```" not in text and "~~~" not in text:
        return text
    _, fences = _regions(text)
    return _mask_ranges(text, [(start, end) for start, end, _, _ in fences], columns=False)


def without_html_comments(text: str) -> str:
    """Mask HTML comments, preserving comment-like strings in code and offsets."""
    if "<!--" not in text:
        return text
    comments, _ = _regions(text)
    return _mask_ranges(text, comments, columns=True)


def active_text(text: str) -> str:
    """Hide comments and fences classified together in the original source.

    Re-parsing a comment mask would turn ``-->``` `` into an indented fence.
    Both masks therefore use the same source ranges; comments retain their
    widths so the fence offsets remain valid until their lines are blanked.
    """
    comments, fences = _regions(text)
    visible = _mask_ranges(text, comments, columns=True)
    return _mask_ranges(visible, [(start, end) for start, end, _, _ in fences], columns=False)


def markdown_section(text: str, title: str, *, allow_suffix: bool = False) -> str | None:
    """Read an active level-two section, retaining its literal example blocks."""
    # ATX headings are block syntax; an unmatched inline backtick in preceding
    # prose cannot swallow one. Fences/comments are the relevant exclusions.
    visible = active_text(text)
    lines = []
    found = False
    for original, line in zip(text.split("\n"), visible.split("\n")):
        # Masking a comment prefix must not create a block start: ``-->## X``
        # becomes three spaces followed by hashes, but was never an ATX heading.
        heading = re.match(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*)?$", line.removesuffix("\r")) \
            if ATX_START.match(original) else None
        if heading and len(heading.group(1)) <= 2:
            if found:
                break
            name = heading.group(2) or ""
            found = len(heading.group(1)) == 2 and (
                name == title or allow_suffix and name.startswith(title + " ")
            )
            continue
        if found:
            lines.append(original)
    return "\n".join(lines) if found else None


def fenced_blocks(text: str):
    """Yield active fenced-block bodies, accepting backticks and tilde fences."""
    _, fences = _regions(text)
    for _, _, start, end in fences:
        body = text[start:end].removesuffix("\n")
        yield "\n".join(line.removesuffix("\r") for line in body.split("\n"))
