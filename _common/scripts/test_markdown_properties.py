"""Generated checks for the documented Markdown subset, not full CommonMark.

Expected masks are constructed from semantic fragments before parsing. The
inline oracle deliberately searches every later delimiter; it shares no regex
or lookup table with the implementation. Its exhaustive domain is all 37,449
sequences of 0..5 tokens from INLINE_ALPHABET (concatenations can coincide).
That is bounded checking, not a proof for arbitrary Markdown.

Run: python3 -m unittest discover -s _common/scripts -p test_markdown_properties.py
Failures record the seed, input, source hash, and a deletion-minimal input when
the property has a standalone oracle. No network or optional dependency is used.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import itertools
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _markdown as markdown


SEED = 0x4D41524B
INLINE_ALPHABET = ("`", "``", "```", "x", " ", "\n", "\n\n", "\r\n\r\n")
UNICODE_SEPARATORS = ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")
INDENTS = ("    ", "     ", "\t", " \t", "  \t", "   \t", "\t ")


def blanked(text: str) -> str:
    """The specified position-preserving replacement, independent of parsing."""
    return "".join("\n" if character == "\n" else " " for character in text)


def inline_reference(text: str) -> str:
    """Slow greedy pairing of maximal runs, stopping at empty physical lines."""
    runs = []
    position = 0
    while position < len(text):
        if text[position] != "`":
            position += 1
            continue
        start = position
        while position < len(text) and text[position] == "`":
            position += 1
        runs.append((start, position))
    result = list(text)
    opening = 0
    while opening < len(runs):
        start, end = runs[opening]
        for closing in range(opening + 1, len(runs)):
            close_start, close_end = runs[closing]
            between = text[end:close_start].split("\n")
            if any(not line.removesuffix("\r").strip(" \t") for line in between[1:-1]):
                break
            if end - start == close_end - close_start:
                result[start:close_end] = blanked(text[start:close_end])
                opening = closing
                break
        opening += 1
    return "".join(result)


def deletion_minimal(text: str, violates) -> str:
    """Shrink only while the same predicate fails; then recheck each deletion."""
    width = max(1, len(text) // 2)
    while width:
        position = 0
        while position + width <= len(text):
            candidate = text[:position] + text[position + width:]
            if violates(candidate):
                text = candidate
                position = 0
            else:
                position += 1
        width //= 2
    return text


@dataclass(frozen=True)
class Fragment:
    source: str
    html_mask: str
    fence_mask: str


def semantic_fragments(rng: random.Random) -> list[Fragment]:
    """Generate source and expectations from known construct ownership."""
    word = "value" + str(rng.randrange(100000))
    plain = word + rng.choice(UNICODE_SEPARATORS) + "prose"
    ticks = "`" * rng.randint(1, 7)
    inline = "Example " + ticks + rng.choice(("<!--", "<!-- literal -->", "x\n<!--\ny")) + ticks
    comment = "<!-- " + ticks + "\n~~~\n## Decoy\n" + word + "\n-->"
    marker = rng.choice(("`", "~"))
    fence = marker * rng.randint(4, 8)
    source = " " * rng.randrange(4) + fence + "text\n<!--\n## Decoy\n" + marker * 2 + "\n-->\n" + fence
    indented = rng.choice(INDENTS) + "<!-- " + word
    fragments = [
        Fragment(plain, plain, plain),
        Fragment(inline, inline, inline),
        Fragment(comment, blanked(comment), comment),
        Fragment(source, source, "\n" * source.count("\n")),
        Fragment(indented, indented, indented),
    ]
    rng.shuffle(fragments)
    return fragments


class GeneratedCase(unittest.TestCase):
    def assert_property(self, text: str, predicate, *, case, seed=SEED) -> None:
        if predicate(text):
            return
        smallest = deletion_minimal(text, lambda value: not predicate(value))
        self.assertFalse(predicate(smallest), "shrinking lost the original violation")
        digest = hashlib.sha256(Path(markdown.__file__).read_bytes()).hexdigest()
        self.fail(f"seed={seed}; case={case!r}; source_sha256={digest}; "
                  f"input={text!r}; deletion_minimal={smallest!r}")


class InlineCodeProperties(GeneratedCase):
    def test_short_token_sequences_match_independent_reference(self):
        count = 0
        for size in range(6):
            for tokens in itertools.product(INLINE_ALPHABET, repeat=size):
                text = "".join(tokens)
                self.assert_property(text, lambda value: markdown.without_inline_code(value)
                                     == inline_reference(value), case=tokens)
                count += 1
        self.assertEqual(count, 37449)

    def test_seeded_inline_documents_match_independent_reference(self):
        rng = random.Random(SEED)
        alphabet = INLINE_ALPHABET + ("\r\n \t\r\n", "α", "\u2028", "<!--", "-->")
        for case in range(512):
            text = "".join(rng.choice(alphabet) for _ in range(rng.randrange(40)))
            self.assert_property(text, lambda value: markdown.without_inline_code(value)
                                 == inline_reference(value), case=case)

    def test_blank_paragraphs_are_hard_boundaries(self):
        for width, newline, spaces in itertools.product(range(1, 9), ("\n", "\r\n"), ("", " ", "\t", " \t")):
            ticks = "`" * width
            text = ticks + "literal" + newline + spaces + newline + "## Recipes" + newline + ticks + "after"
            with self.subTest(width=width, newline=newline, spaces=spaces):
                self.assertEqual(markdown.without_inline_code(text), text)

    def test_inline_literal_comments_are_preserved(self):
        for width, body in itertools.product(range(1, 9), ("<!--", "<!-- example -->", "before\n<!--\nafter")):
            ticks = "`" * width
            text = "Example " + ticks + body + ticks + " ends."
            with self.subTest(width=width, body=body):
                self.assertEqual(markdown.without_html_comments(text), text)
                self.assertEqual(markdown.without_inline_code(text), "Example " + blanked(ticks + body + ticks) + " ends.")

    def test_standalone_inline_mask_keeps_its_paragraph_contract(self):
        # Block precedence belongs to the combined scanner. This helper has
        # always paired equal runs within a nonblank paragraph, including #.
        for level, width in itertools.product(range(1, 7), range(1, 5)):
            ticks = "`" * width
            text = ticks + "before\n" + "#" * level + " Heading\nafter" + ticks
            with self.subTest(level=level, width=width):
                self.assertEqual(markdown.without_inline_code(text), blanked(text))

    def test_carriage_returns_inside_a_line_are_literal(self):
        # Exactly one terminal CR can belong to CRLF. An internal CR remains
        # literal, so stripping every CR would invent a paragraph boundary.
        for text in ("`\n\r \n`", "`\n\r\r\n`"):
            self.assertEqual(markdown.without_inline_code(text), blanked(text))
        for width, left, count, right, newline in itertools.product(
            range(1, 7), ("", " ", "\t", " \t"), range(1, 4), ("", " ", "\t", " \t"), ("\n", "\r\n")
        ):
            if count == 1 and not right and newline == "\n":
                # This is a real blank CRLF line, outside the internal-CR
                # property; test_blank_paragraphs_are_hard_boundaries covers it.
                continue
            ticks = "`" * width
            text = ticks + "before" + newline + left + "\r" * count + right + newline + "after" + ticks
            with self.subTest(width=width, left=left, count=count, right=right, newline=newline):
                self.assertEqual(inline_reference(text), blanked(text))
                self.assertEqual(markdown.without_inline_code(text), blanked(text))


class MaskProperties(GeneratedCase):
    def test_position_preserving_masks(self):
        rng = random.Random(SEED + 1)
        alphabet = INLINE_ALPHABET + UNICODE_SEPARATORS + ("<!--", "-->", "~~~", "\t", "    ", "## ", "文")
        for case in range(512):
            text = "".join(rng.choice(alphabet) for _ in range(rng.randrange(48)))
            for mask in (markdown.without_inline_code, markdown.without_html_comments):
                def preserves(value):
                    result = mask(value)
                    return len(result) == len(value) and all(
                        new == old if old == "\n" else new in (old, " ")
                        for old, new in zip(value, result)
                    )
                self.assert_property(text, preserves, case=(case, mask.__name__), seed=SEED + 1)

    def test_generated_semantic_fragments(self):
        rng = random.Random(SEED + 2)
        for case in range(256):
            fragments = semantic_fragments(rng)
            text = "\n\n".join(fragment.source for fragment in fragments)
            with self.subTest(seed=SEED + 2, case=case, text=text):
                self.assertEqual(markdown.without_html_comments(text), "\n\n".join(fragment.html_mask for fragment in fragments))
                self.assertEqual(markdown.without_fenced_examples(text), "\n\n".join(fragment.fence_mask for fragment in fragments))

    def test_indented_literals_do_not_open_comments(self):
        for indent, literal, newline in itertools.product(INDENTS, ("<!--", "<!-- ` example", "<!-- done -->"), ("\n", "\r\n")):
            text = indent + literal + newline * 2 + "## Recipes" + newline + "real"
            with self.subTest(indent=indent, literal=literal, newline=newline):
                self.assertEqual(markdown.without_html_comments(text), text)
                self.assertEqual(markdown.markdown_section(text, "Recipes"), "real")

    def test_comments_close_before_later_backticks(self):
        for width in range(1, 9):
            ticks = "`" * width
            comment = "<!-- " + ticks + " -->"
            prefix = comment + ticks
            text = prefix + "\n~~~\n## Recipes\nfake\n~~~\nlive"
            with self.subTest(width=width):
                self.assertEqual(markdown.without_fenced_examples(text), prefix + "\n\n\n\n\nlive")
                self.assertEqual(markdown.without_html_comments(text), blanked(comment) + ticks + text[len(prefix):])

    def test_multiline_inline_literals_do_not_suppress_fences(self):
        for width in range(1, 9):
            ticks = "`" * width
            prefix = "Example " + ticks + "\n<!--\nend" + ticks + "\n\n"
            text = prefix + "~~~\n## Recipes\nfake\n~~~\n"
            with self.subTest(width=width):
                self.assertEqual(markdown.without_fenced_examples(text), prefix + "\n\n\n\n")
                self.assertIsNone(markdown.markdown_section(text, "Recipes"))
        original = "`\n<!--\n`\n\n~~~\n## Recipes\nfake\n~~~\n"
        self.assertIsNone(markdown.markdown_section(original, "Recipes"))

    def test_atx_heading_ends_inline_context(self):
        for level, indent, width in itertools.product(range(1, 7), range(4), (1, 2, 4)):
            ticks = "`" * width
            text = "A " + ticks + "literal\n" + " " * indent + "#" * level + " Boundary\n" \
                "<!--\n## Recipes\nfake\n-->\n" + ticks + "end"
            with self.subTest(level=level, indent=indent, width=width):
                self.assertIsNone(markdown.markdown_section(text, "Recipes"))

    def test_empty_atx_headings_end_inline_context(self):
        for level, indent, width, newline in itertools.product(range(1, 8), range(4), (1, 2), ("\n", "\r\n")):
            ticks = "`" * width
            comment = "<!-- hidden -->"
            text = "A " + ticks + "literal" + newline + " " * indent + "#" * level + newline \
                + comment + newline + "after" + ticks
            expected = text.replace(comment, blanked(comment)) if level <= 6 else text
            with self.subTest(level=level, indent=indent, width=width, newline=newline):
                self.assertEqual(markdown.without_html_comments(text), expected)

    def test_comment_closers_cannot_manufacture_fences(self):
        from _recipes import active_text
        for lines, newline, marker, width in itertools.product(range(3), ("\n", "\r\n"), ("`", "~"), range(3, 7)):
            comment = "<!--" + newline + ("note" + newline) * lines + "-->"
            suffix = marker * width + newline + "## Recipes" + newline + "live"
            text = comment + suffix
            with self.subTest(lines=lines, newline=newline, marker=marker, width=width):
                self.assertEqual(markdown.without_fenced_examples(text), text)
                self.assertEqual(markdown.markdown_section(text, "Recipes"), "live")
                self.assertEqual(active_text(text), blanked(comment) + suffix)

    def test_comment_closers_cannot_manufacture_headings(self):
        for lines, newline, level in itertools.product(range(3), ("\n", "\r\n"), range(1, 7)):
            comment = "<!--" + newline + ("note" + newline) * lines + "-->"
            fake_heading = comment + "#" * level + " Recipes" + newline + "live"
            body = "real" + newline + fake_heading
            with self.subTest(lines=lines, newline=newline, level=level):
                self.assertIsNone(markdown.markdown_section(fake_heading, "Recipes"))
                self.assertEqual(markdown.markdown_section("## Recipes" + newline + body, "Recipes"), body)


class BlockProperties(unittest.TestCase):
    def test_empty_headings_bound_sections_and_dispatches(self):
        from test_routing_regressions import recipes
        for level, indent, newline, trailing in itertools.product(range(1, 8), range(5), ("\n", "\r\n"), ("", " ", "\t")):
            heading = " " * indent + "#" * level + trailing
            body = "before" + newline + heading + newline + "after"
            stops_section = level <= 2 and indent <= 3
            expected = "before" + ("\r" if newline == "\r\n" else "") if stops_section else body
            dispatches = "## Subcommand Dispatch" + newline + "**Default dispatch:** `phase:BEFORE`" \
                + newline + heading + newline + "**Default dispatch:** `phase:AFTER`"
            with self.subTest(level=level, indent=indent, newline=newline, trailing=trailing):
                self.assertEqual(markdown.markdown_section("## Recipes" + newline + body, "Recipes"), expected)
                self.assertEqual(recipes.default_dispatches(dispatches), ["phase:BEFORE"] if stops_section
                                 else ["phase:BEFORE", "phase:AFTER"])

    def test_fence_character_length_and_closing_info(self):
        for marker, width, indent, delta, same, info in itertools.product(
            ("`", "~"), range(3, 7), (0, 3), (-1, 0, 1), (False, True), ("", " \t", "text")
        ):
            opening = " " * indent + marker * width + "language"
            character = marker if same else ("~" if marker == "`" else "`")
            closing = " " * indent + character * (width + delta) + info
            text = opening + "\nfirst\n" + closing + "\nlast"
            closes = same and delta >= 0 and info != "text"
            expected = "first" if closes else "first\n" + closing + "\nlast"
            with self.subTest(marker=marker, width=width, indent=indent, delta=delta, same=same, info=info):
                self.assertEqual(list(markdown.fenced_blocks(text)), [expected])
                self.assertEqual(markdown.without_fenced_examples(text), "\n\n\nlast" if closes else "\n\n\n")

    def test_literal_fence_info_is_not_a_block(self):
        for prefix in ("```inline```", "```` info `", "    ```text", "\t```text", " \t~~~"):
            text = prefix + "\n\n## Recipes\nreal"
            with self.subTest(prefix=prefix):
                self.assertEqual(markdown.without_fenced_examples(text), text)
                self.assertEqual(markdown.markdown_section(text, "Recipes"), "real")

    def test_unicode_separators_do_not_start_fences(self):
        for separator in UNICODE_SEPARATORS:
            text = "prefix" + separator + "```\nx\n```\ntail"
            with self.subTest(separator=separator):
                self.assertEqual(list(markdown.fenced_blocks(text)), ["tail"])
                self.assertEqual(markdown.without_html_comments("a" + separator + "b\n<!-- hidden -->\nvisible"),
                                 "a" + separator + "b\n" + " " * len("<!-- hidden -->") + "\nvisible")

    def test_crlf_fence_bodies_keep_existing_normalization(self):
        for marker in ("```", "~~~~"):
            for separator in UNICODE_SEPARATORS:
                body = "a" + separator + "b\nsecond"
                text = (marker + "\n" + body + "\n" + marker).replace("\n", "\r\n")
                with self.subTest(marker=marker, separator=separator):
                    self.assertEqual(list(markdown.fenced_blocks(text)), [body])

    def test_generated_sections_retain_original_bodies(self):
        rng = random.Random(SEED + 3)
        for case in range(128):
            prefix = "\n\n".join(fragment.source for fragment in semantic_fragments(rng))
            body = "live " + str(case) + "\n### Deep\n~~~\n## Recipes\nexample\n~~~\n<!--\n## Stop\n-->\ntail"
            suffix = rng.choice(("", " extra"))
            heading = " " * rng.randrange(4) + "## Recipes" + suffix + rng.choice(("", " ###"))
            boundary = rng.choice(("# Stop", "## Stop"))
            text = prefix + "\n\n" + heading + "\n" + body + "\n" + boundary + "\nexcluded"
            with self.subTest(seed=SEED + 3, case=case, text=text):
                self.assertEqual(markdown.markdown_section(text, "Recipes", allow_suffix=True), body)
                self.assertEqual(markdown.markdown_section(text, "Recipes"), None if suffix else body)


class ConsumerRegressions(unittest.TestCase):
    def test_comment_closers_cannot_supply_default_dispatches(self):
        from test_routing_regressions import recipes
        for lines, newline, marker, continued in itertools.product(
            range(3), ("\n", "\r\n"), ("", "- ", "1. "), (False, True)
        ):
            comment = "<!--" + newline + ("note" + newline) * lines + "-->"
            declaration = marker + "**Default dispatch:**" + (newline if continued else " ") + "`phase:CLASSIFY`"
            prefix = "## Subcommand Dispatch" + newline
            with self.subTest(lines=lines, newline=newline, marker=marker, continued=continued):
                self.assertEqual(recipes.default_dispatches(prefix + comment + declaration), [])
                self.assertEqual(recipes.default_dispatches(prefix + comment + newline + declaration), ["phase:CLASSIFY"])
                mixed = prefix + comment + declaration + newline + "**Default dispatch:** `workflow:validate`"
                self.assertEqual(recipes.default_dispatches(mixed), ["workflow:validate"])

    def test_comment_closers_cannot_supply_required_dispatch_headings(self):
        from test_routing_regressions import recipes, TABLE
        for lines, newline, suffix in itertools.product(range(3), ("\n", "\r\n"), ("", " extra")):
            prefix = ("## Recipes\n" + TABLE).replace("\n", newline)
            comment = "<!--" + newline + ("note" + newline) * lines + "-->"
            heading = "## Subcommand Dispatch" + suffix + newline
            with self.subTest(lines=lines, newline=newline, suffix=suffix):
                issues = recipes.heading_issues(prefix + comment + heading)
                self.assertTrue(any("H-REC-01" in issue for issue in issues), issues)
                self.assertFalse(any("H-REC-02" in issue for issue in issues), issues)
                actual = recipes.heading_issues(prefix + comment + newline + heading)
                self.assertEqual(any("H-REC-01" in issue for issue in actual), bool(suffix))
                self.assertEqual(any("H-REC-02" in issue for issue in actual), bool(suffix))

    def test_comment_closers_cannot_supply_recipe_table_headers(self):
        from test_routing_regressions import directory, TABLE
        for lines, newline, indent in itertools.product(range(3), ("\n", "\r\n"), ("", "   ")):
            comment = "<!--" + newline + ("note" + newline) * lines + "-->"
            table = newline.join(indent + line for line in TABLE.strip().split("\n"))
            prefix = "## Recipes" + newline
            with self.subTest(lines=lines, newline=newline, indent=indent):
                self.assertEqual(directory.extract_recipes(prefix + comment + table), [])
                self.assertEqual(directory.extract_recipes(prefix + comment + newline + table), [("bug", True)])

    def test_published_recipes_cannot_come_from_hidden_examples(self):
        from test_routing_regressions import directory, TABLE
        for width in (1, 2, 4):
            ticks = "`" * width
            content = "Example " + ticks + "\n<!--\nend" + ticks + "\n\n~~~\n## Recipes\n" \
                + TABLE.replace("`bug`", "`fake`") + "~~~\n"
            with self.subTest(width=width):
                self.assertEqual(directory.extract_recipes(content), [])

    def test_literal_comment_does_not_invent_contract_delivery(self):
        from test_audit_checker_regressions import contracts
        for width in (1, 2, 4):
            ticks = "`" * width
            text = "<!-- " + ticks + " -->" + ticks + "\n~~~\n`_common/FAKE.md`\n~~~\n"
            with self.subTest(width=width):
                self.assertEqual(contracts.named_refs(text), [])

    def test_literal_comment_does_not_register_example_lessons(self):
        from test_audit_checker_regressions import lessons
        for width in (1, 2, 4):
            ticks = "`" * width
            text = "<!-- " + ticks + " -->" + ticks + "\n~~~\n" \
                "| ID | What happened | F | Mechanism | Where | Added |\n" \
                "|---|---|---|---|---|---|\n" \
                "| L001 | example | F1 | example | example | 2026-01-01 |\n~~~\n"
            with self.subTest(width=width):
                self.assertEqual(lessons.parse_rows(text), [])


if __name__ == "__main__":
    unittest.main()
