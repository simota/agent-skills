#!/usr/bin/env python3
"""Re-run generated Markdown properties on historical and current implementations.

No checkout, network access, source rewriting, or new package is required. The
frontmatter consumer uses the repository's existing PyYAML dependency. Historical
helpers are imported from the same Git revision as their consumer. This command
is deliberately separate from the ordinary, history-independent test suite.
"""

from __future__ import annotations

import argparse
import contextlib
from dataclasses import asdict, dataclass, field
import hashlib
import importlib.abc
import importlib.metadata
import importlib.util
import io
import itertools
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import types


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "_common/scripts"
BASELINE = "b17017cb8d32e0334c57fc540bf372989643da39"
INTRODUCTION = "b94bc5f5b02cd30d693ba48bbd50cd4adf4c8b9c"
SECTIONS = "bd5d9cd61c0718c3c093e9cfcce2bd20e9cb4104"
PARAGRAPHS = "1e2138308d4398e861a0873835142b288ce36e9f"
OFFSETS = "350ad2b18cb8092a3c8c0ccc15e97622a78f2634"
HELPERS = ("_corpus", "_markdown", "_recipes")
CONSUMERS = (
    "lint-contracts", "lint-frontmatter", "lint-lessons", "routing-oracle",
    "generate-recipes-directory", "validate-recipes", "task-battery-check",
)
HEADINGS = (
    "Trigger Guidance", "Core Contract", "Boundaries", "Collaboration",
    "Workflow", "Recipes", "Subcommand Dispatch", "Output Requirements",
    "Reference Map", "Operational", "AUTORUN Support", "Nexus Hub Mode",
)
CAPABILITIES = (
    "<!--\nCAPABILITIES_SUMMARY:\nCOLLABORATION_PATTERNS:\n"
    "PROJECT_AFFINITY:\nBIDIRECTIONAL_PARTNERS:\n-->\n"
)
FALLBACK = "Fallback: fallback_taken = compass-invoked | architect-invoked | neither"
TABLE = "| Recipe | Subcommand | Default? |\n|---|---|---|\n| Bug | `bug` | ✓ |\n"


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def digest(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def canonical(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class Case:
    name: str
    operation: str
    text: str
    expected: object
    parameters: dict = field(default_factory=dict)
    original: bool = False


@dataclass
class Family:
    ident: str
    title: str
    fixed: str
    cases: list[Case]
    classification: str = "historical_defect"


def recipe_table(command: str) -> str:
    return TABLE.replace("`bug`", f"`{command}`")


def wrapped(text: str, marker: str, indent: str = "") -> str:
    if marker == "comment":
        return "<!--\n" + text + "-->\n"
    return indent + marker + "markdown\n" + text + indent + marker + "\n"


def reference_case(name: str, prefix: str, path: str, *, original=False) -> Case:
    return Case(name, "references", prefix + f"`{path}`\n",
                [[prefix.count("\n") + 1, path]], original=original)


def families() -> list[Family]:
    """Construct expectations from fixture structure, never from the parser."""
    result = []
    paths = ("_common/CONTRACT.md", "reference/check.md", "reference/a-b.md")
    lengths = (3, 4, 5, 8)
    cases = [reference_case("original-inline", "```inline```\n\n", paths[0], original=True)]
    for indent, length, path in itertools.product(("", " ", "   "), lengths, paths):
        prefix = indent + "`" * length + "literal" + "`" * length + "\n\n"
        cases.append(reference_case(f"inline-{len(cases)}", prefix, path))
    result.append(Family("M01", "Inline backticks must not open a fence", INTRODUCTION, cases))

    cases = [reference_case("original-indented", "    ```md\n\n", paths[0], original=True)]
    for indent, marker, length, path in itertools.product(
            ("    ", "     ", "        ", "\t", " \t"), ("`", "~"), lengths, paths):
        cases.append(reference_case(f"indented-{len(cases)}", indent + marker * length + "md\n\n", path))
    result.append(Family("M02", "Indented fence shapes must not hide live references", INTRODUCTION, cases))

    cases = [reference_case("original-comment-fence", "<!--\n```md\n-->\n\n", paths[0], original=True)]
    for indent, marker, length, path in itertools.product(("", " ", "   "), ("`", "~"), lengths, paths):
        prefix = "<!--\n" + indent + marker * length + "md\n-->\n\n"
        cases.append(reference_case(f"comment-fence-{len(cases)}", prefix, path))
    result.append(Family("M03", "Fences inside comments must not change block state", INTRODUCTION, cases))

    headings = "\n".join("## " + heading for heading in HEADINGS) + "\n"
    register = (
        "| ID | What happened | F | Mechanism | Where | Added |\n"
        "|---|---|---|---|---|---|\n"
        "| L001 | An invalid file passed | F3 | A checker rejects invalid input | "
        "`_common/check.py` | 2026-12-04 |\n"
    )
    cases = [Case("original-lesson-example", "lesson_ids", wrapped(register, "```"), [], original=True)]
    for marker, indent in itertools.product(("```", "````", "~~~~", "~~~~~~~~"), ("", " ", "   ")):
        for operation, body, expected, params in (
            ("lesson_ids", register, [], {}),
            ("frontmatter_finding", headings, True, {"item": "ST1"}),
            ("frontmatter_finding", CAPABILITIES, True, {"item": "H1"}),
        ):
            cases.append(Case(f"inert-example-{len(cases)}", operation,
                              wrapped(body, marker, indent), expected, params))
    cases.append(Case("original-commented-headings", "frontmatter_finding",
                      wrapped(headings, "comment"), True, {"item": "ST1"}, True))
    cases.append(Case("original-capability-example", "frontmatter_finding",
                      wrapped(CAPABILITIES, "```"), True, {"item": "H1"}, True))
    cases.append(Case("live-headings-after-short-inner-fence", "frontmatter_finding",
                      "````md\n```\n## Example\n```\n````\n" + headings,
                      False, {"item": "ST1"}))
    result.append(Family("M04", "Examples must not become structural declarations", INTRODUCTION, cases))

    cases = []
    for marker, command in itertools.product(("comment", "```", "~~~~", "`````"), ("bug", "route", "verify-now")):
        live = "## Recipes\n" + recipe_table(command)
        decoy = "## Recipes\n" + recipe_table("decoy")
        cases.append(Case(f"decoy-{len(cases)}", "recipes", wrapped(decoy, marker) + live,
                          [[command, True]], original=marker == "comment" and command == "bug"))
        cases.append(Case(f"duplicate-{len(cases)}", "recipes",
                          live + "\n" + wrapped(recipe_table(command), marker), [[command, True]],
                          original=marker == "```" and command == "bug"))
        cases.append(Case(f"default-{len(cases)}", "defaults", live + "\n## Subcommand Dispatch\n"
                          + wrapped("**Default dispatch:** `phase:CLASSIFY`\n", marker), [],
                          original=marker == "comment" and command == "bug"))
        cases.append(Case(f"dispatch-heading-{len(cases)}", "dispatch_missing",
                          live + "\n" + wrapped("## Subcommand Dispatch\n", marker), True,
                          original=marker == "comment" and command == "bug"))
        cases.append(Case(f"battery-evidence-{len(cases)}", "battery_passes",
                          wrapped("required evidence\n", marker), 0,
                          original=command == "bug" and marker in ("comment", "```")))
        coverage = "| # | Input | Route |\n|---|---|---|\n| 1 | retired | route |\n"
        cases.append(Case(f"battery-coverage-{len(cases)}", "battery_gap", wrapped(coverage, marker), True,
                          original=marker == "comment" and command == "bug"))
        exception = "**Bare-subcommand exception.** Route to GATE.\n"
        cases.append(Case(f"dispatch-exception-{len(cases)}", "bare_exception_missing",
                          "## Recipes\ndispatch allowlist only\n```\noptimize\n```\n"
                          "## Subcommand Dispatch\n" + wrapped(exception, marker), True,
                          original=marker == "comment" and command == "bug"))
    # The active template is broken; an earlier commented valid one cannot repair it.
    cases.append(Case("original-commented-template", "fallback_levels",
                      "## NEXUS_COMPLETE\n" + wrapped("```\n" + FALLBACK + "\n```\n", "comment")
                      + "```\nTask: actual template without fallback\n```\n", ["ERROR"], original=True))
    result.append(Family("M05", "Inert routing evidence must not satisfy live contracts", SECTIONS, cases))

    cases = []
    for width, gap, title in itertools.product((1, 2, 3, 5), ("\n\n", "\n \n", "\n\t\n"), ("Target", "Recipes", "NEXUS_COMPLETE")):
        ticks = "`" * width
        body = "body " + ticks + "code" + ticks
        text = "A literal unmatched " + ticks + " in prose." + gap + "## " + title + "\n" + body + "\n"
        cases.append(Case(f"paragraph-section-{len(cases)}", "section", text, body,
                          {"title": title}, width == 1 and gap == "\n\n" and title == "Recipes"))
    result.append(Family("M06", "A preceding literal tick must not hide a section", SECTIONS, cases))

    cases = []
    for width, title, note in itertools.product((1, 2, 3, 5), ("Target", "Recipes"), ("retired", "ignored")):
        ticks = "`" * width
        body = "body " + ticks + "code" + ticks
        text = "<!-- " + note + " " + ticks + " note -->\n## " + title + "\n" + body + "\n"
        cases.append(Case(f"comment-section-{len(cases)}", "section", text, body, {"title": title},
                          width == 1 and title == "Recipes" and note == "retired"))
    result.append(Family("M07", "Ticks inside a comment must not consume live structure", SECTIONS, cases))

    cases = []
    for char, length, indent in itertools.product(("`", "~"), lengths, ("", " ", "   ")):
        marker = char * length
        # A shorter same-character marker belongs to the body of the longer fence.
        inner = char * 3 + "\n" if length > 3 else ""
        text = "## NEXUS_COMPLETE\n" + indent + marker + "text\n" + inner + FALLBACK + "\n" + indent + marker + "\n"
        cases.append(Case(f"template-{len(cases)}", "fallback_levels", text, [],
                          original=char == "~" and length == 3 and not indent))
    cases.append(Case("original-long-template", "fallback_levels",
                      "## NEXUS_COMPLETE\n````text\n" + FALLBACK + "\n````\n", [], original=True))
    result.append(Family("M08", "Template bodies obey fence type and minimum length", SECTIONS, cases))

    cases = []
    for width, phrase in itertools.product((1, 2, 3, 4, 7), ("remember to", "be careful", "should")):
        ticks = "`" * width
        text = "The checker rejects " + ticks + phrase + ticks + " in rules."
        cases.append(Case(f"quoted-intention-{len(cases)}", "stripped_words", text,
                          ["The", "checker", "rejects", "in", "rules."]))
        if width > 1:
            text = "The checker rejects " + ticks + " `" + phrase + "` " + ticks + " in rules."
            cases.append(Case(f"nested-ticks-{len(cases)}", "stripped_words", text,
                              ["The", "checker", "rejects", "in", "rules."]))
    cases.append(Case("original-double-tick", "stripped_words", "The checker rejects ``remember to``",
                      ["The", "checker", "rejects"], original=True))
    result.append(Family("M09", "Multi-tick inline code cannot expose quoted intentions", SECTIONS, cases))

    cases = []
    for width, gap, payload in itertools.product((1, 2, 3, 5), ("\n\n", "\n \n", "\n\t\n"), ("code", "<!-- fake -->")):
        ticks = "`" * width
        before = "Press the " + ticks + " key to toggle." + gap + "## Trigger Guidance\n"
        quoted = ticks + payload + ticks
        after = " span after the stray backtick."
        cases.append(Case(f"inline-paragraph-{len(cases)}", "inline_mask", before + quoted + after,
                          before + " " * len(quoted) + after,
                          original=width == 1 and gap == "\n\n" and payload == "code"))
    result.append(Family("M10", "Inline masks stop at blank paragraphs", PARAGRAPHS, cases))

    cases = []
    for separator, repeat, hidden in itertools.product(
            ("\u2028", "\u2029", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85"),
            (1, 2, 4), ("hidden", "line one\nline two")):
        before = "a" + separator * repeat + "b\n"
        comment = "<!-- " + hidden + " -->"
        after = "\nvisible"
        expected = before + "".join("\n" if char == "\n" else " " for char in comment) + after
        cases.append(Case(f"unicode-offset-{len(cases)}", "comment_mask", before + comment + after, expected,
                          original=separator == "\u2028" and repeat == 1 and hidden == "hidden"))
    result.append(Family("M11", "Non-LF separators cannot shift comment masks", OFFSETS, cases))

    cases = []
    for newline, indent, closing in itertools.product(("\n", "\r\n"), ("", " ", "   "), ("", " ##")):
        text = "# A" + newline * 2 + indent + "## Sec" + closing + newline + "body" + newline
        cases.append(Case(f"heading-compatibility-{len(cases)}", "direct_section", text, "body", {"title": "Sec"},
                          newline == "\r\n" and not indent and not closing))
    result.append(Family("C01", "CRLF headings remain readable after line-split changes", OFFSETS, cases, "compatibility"))
    # Original regressions and Cartesian boundaries sometimes coincide. Keep
    # their provenance, but do not count the same property/input twice.
    for family in result:
        unique = {}
        for case in family.cases:
            key = canonical([case.operation, case.text, case.expected, case.parameters])
            if key not in unique or case.original:
                unique[key] = case
        family.cases = list(unique.values())
    return result


class Sources:
    """A source snapshot. Missing historical files never fall back to the worktree."""

    def __init__(self, ref: str):
        self.ref = ref
        self.files: dict[str, bytes] = {}
        if ref == "worktree":
            self.files = {name: (SCRIPTS / f"{name}.py").read_bytes() for name in HELPERS + CONSUMERS}

    def read(self, name: str) -> bytes:
        if name not in self.files:
            self.files[name] = subprocess.check_output(
                ["git", "show", f"{self.ref}:_common/scripts/{name}.py"], cwd=ROOT,
            )
        return self.files[name]


class RevisionImports(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Isolate imports so a historical consumer cannot use a newer helper."""

    def __init__(self, source: Sources):
        self.source = source
        self.modules: dict[str, types.ModuleType] = {}
        self.used: dict[str, str] = {}
        self.saved: dict[str, types.ModuleType] = {}

    def __enter__(self):
        for name in HELPERS:
            if name in sys.modules:
                self.saved[name] = sys.modules.pop(name)
        sys.meta_path.insert(0, self)
        return self

    def __exit__(self, *_):
        sys.meta_path.remove(self)
        for name in self.modules:
            sys.modules.pop(name, None)
        for name in HELPERS:
            sys.modules.pop(name, None)
        sys.modules.update(self.saved)

    def find_spec(self, fullname, path=None, target=None):
        if fullname in HELPERS:
            return importlib.util.spec_from_loader(fullname, self)
        return None

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        name = module.__name__.removeprefix("markdown_history_")
        raw = self.source.read(name)
        path = SCRIPTS / f"{name}.py"
        module.__file__ = str(path)
        self.used[str(path.relative_to(ROOT))] = digest(raw)
        self.modules[module.__name__] = module
        exec(compile(raw, str(path), "exec"), module.__dict__)

    def load(self, name: str):
        alias = name if name in HELPERS else "markdown_history_" + name
        if alias not in self.modules:
            spec = importlib.util.spec_from_loader(alias, self)
            module = importlib.util.module_from_spec(spec)
            sys.modules[alias] = module
            self.exec_module(module)
        return self.modules[alias]


class Consumer:
    def __init__(self, imports: RevisionImports, root: Path):
        self.imports = imports
        self.root = root

    def file(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def observe(self, case: Case):
        load = self.imports.load
        operation, text = case.operation, case.text
        if operation == "references":
            return [list(item) for item in load("lint-contracts").named_refs(text)]
        if operation == "lesson_ids":
            return [cells[0] for _, cells in load("lint-lessons").parse_rows(text)]
        if operation == "frontmatter_finding":
            module = load("lint-frontmatter")
            module.REPO_ROOT = self.root
            path = self.file("example/SKILL.md", "---\nname: example\ndescription: Build tools for tests.\n---\n" + text)
            report = module.Report()
            module.lint_skill(path.parent, report)
            return any(item.item == case.parameters["item"] for item in report.findings)
        if operation == "recipes":
            return [list(item) for item in load("generate-recipes-directory").extract_recipes(text)]
        if operation == "defaults":
            return load("validate-recipes").default_dispatches(text)
        if operation == "dispatch_missing":
            return any("H-REC-01" in item for item in load("validate-recipes").heading_issues(text))
        if operation in ("battery_passes", "battery_gap"):
            module = load("task-battery-check")
            path = self.file("battery.md", text)
            module.MECHANICAL_ITEMS = [(1, "fixture", "source", "required evidence")]
            module.JUDGMENT_ITEMS = []
            findings = []
            if operation == "battery_passes":
                module.FILES = {"source": path}
                with contextlib.redirect_stdout(io.StringIO()):
                    return module.check_mechanical_items(findings)
            module.TASK_BATTERY = path
            module.check_battery_coverage(findings)
            return bool(findings)
        if operation in ("section", "direct_section"):
            module = load("routing-oracle" if operation == "section" else "_markdown")
            result = module.markdown_section(text, case.parameters["title"])
            # This property concerns section selection, not an unrelated historical
            # change to preservation of a trailing CRLF/newline in its body.
            return result.rstrip("\r\n") if result is not None else None
        if operation == "bare_exception_missing":
            module = load("routing-oracle")
            module.NEXUS_SKILL = self.file("nexus/SKILL.md", text)
            module.NEXUS_DIR = module.NEXUS_SKILL.parent
            self.file("nexus/reference/task-battery.md", 'bare "optimize"\n')
            findings = []
            module.check_bare_subcommand_dispatch(findings)
            return any(item.level == "ERROR" for item in findings)
        if operation == "fallback_levels":
            module = load("routing-oracle")
            module.OUTPUT_FORMATS = self.file("formats.md", text)
            findings = []
            module.check_fallback_field(findings)
            return sorted(item.level for item in findings)
        if operation == "stripped_words":
            return load("lint-lessons").strip_code(text).split()
        if operation == "inline_mask":
            return load("_markdown").without_inline_code(text)
        if operation == "comment_mask":
            return load("_markdown").without_html_comments(text)
        raise ValueError(f"Unknown operation: {operation}")


def evaluate(family: Family, source: Sources) -> dict:
    outcomes = []
    failures = []
    with RevisionImports(source) as imports, tempfile.TemporaryDirectory(prefix="markdown-history-") as temp:
        consumer = Consumer(imports, Path(temp).resolve())
        for case in family.cases:
            actual = consumer.observe(case)
            passed = actual == case.expected
            outcomes.append({"case": case.name, "passed": passed, "actual": actual})
            if not passed:
                failures.append({**asdict(case), "actual": actual})
        sources = dict(sorted(imports.used.items()))
    return {
        "ref": source.ref, "case_count": len(outcomes), "passed": len(outcomes) - len(failures),
        "failed": len(failures), "source_sha256": sources,
        "case_results": outcomes, "failures": failures,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write complete raw JSON evidence to this file")
    args = parser.parse_args()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text('{"schema_version": 1, "accepted": false, "status": "incomplete"}\n',
                               encoding="utf-8")
    history = git("log", "--format=%H", BASELINE, "--", "_common/scripts/_markdown.py").splitlines()
    expected_history = {INTRODUCTION, SECTIONS, PARAGRAPHS, OFFSETS}
    if set(history) != expected_history:
        raise SystemExit("Historical population differs or clone history is incomplete; refusing to shrink the scope")
    definitions = families()
    sources = {"worktree": Sources("worktree")}
    report = {
        "schema_version": 1, "baseline": BASELINE, "worktree_head": git("rev-parse", "HEAD"),
        "generator_sha256": digest(Path(__file__).read_bytes()),
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "PyYAML": importlib.metadata.version("PyYAML"), "git": git("--version")},
        "generation": {"method": "deterministic Cartesian enumeration", "seed": None},
        "history_population": history,
        "scope": "Markdown helper history and directly affected consumers, not all repository bugs",
        "families": [],
    }
    success = True
    for family in definitions:
        parent = git("rev-parse", family.fixed + "^")
        versions = {}
        for role, ref in (("parent", parent), ("fixed", family.fixed), ("current", "worktree")):
            if ref not in sources:
                sources[ref] = Sources(ref)
            versions[role] = evaluate(family, sources[ref])
        detected = versions["parent"]["failed"] > 0
        accepted = versions["fixed"]["failed"] == versions["current"]["failed"] == 0
        if family.classification == "historical_defect":
            accepted = accepted and detected
        else:
            accepted = accepted and not detected
        success = success and accepted
        catalog = [asdict(case) for case in family.cases]
        report["families"].append({
            "id": family.ident, "title": family.title, "classification": family.classification,
            "fixed_commit": family.fixed, "case_catalog_sha256": digest(canonical(catalog)),
            "cases": catalog, "versions": versions, "historical_failure_detected": detected,
            "accepted": accepted,
        })
        print(f"{family.ident}: parent {versions['parent']['failed']}/{len(catalog)} fail; "
              f"fixed {versions['fixed']['failed']} fail; current {versions['current']['failed']} fail; "
              f"{'PASS' if accepted else 'FAIL'}")
    changed = [name for name, raw in sources["worktree"].files.items()
               if (SCRIPTS / f"{name}.py").read_bytes() != raw]
    report["worktree_sources_changed_during_run"] = changed
    report["accepted"] = success and not changed
    report["status"] = "complete"
    report["summary"] = {
        "historical_defect_families": sum(f.classification == "historical_defect" for f in definitions),
        "compatibility_families": sum(f.classification == "compatibility" for f in definitions),
        "generated_cases": sum(len(f.cases) for f in definitions),
        "executed_cases": sum(len(f.cases) * 3 for f in definitions),
    }
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Evidence: {args.output}")
    if changed:
        print("Current sources changed during this run; rerun against a stable tree", file=sys.stderr)
    return 0 if report["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
