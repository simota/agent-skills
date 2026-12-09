#!/usr/bin/env python3
"""Behavioral tests for source retrieval, activation and live-context accounting.

Every command runs against a small independent repository fixture. Expected
bodies, byte counts and hashes come from the fixture bytes, not from context.py.
No user session, installed CLI, network service or source history is accessed.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).with_name("context.py")
CORE_SECTIONS = ("Contract Precedence", "Execution and Evidence", "Completion Contract")
ACTIVATION_FILES = {
    "authoring": "OPUS_5_AUTHORING.md",
    "handoff": "HANDOFF.md",
    "autorun": "AUTORUN.md",
    "routing": "BOUNDARIES.md",
    "commit": "GIT_GUIDELINES.md",
    "review": "WORK_GATE.md",
    "output": "OUTPUT_STYLE.md",
    "tradeoff": "VALUES.md",
}


class ContextFixture(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="context-tests-")
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name)
        self.repo = self.workspace / "repo"
        self.repo.mkdir()
        self.write("_common/OPERATIONAL.md", "# Operational\n" + "".join(
            f"## {title}\nCORE_BODY_{index}\n" for index, title in enumerate(CORE_SECTIONS)
        ) + "## Pre-Execution Planning\nEXECUTION_PLANNING_BODY\n"
            "## Post-Handoff Rehydration\nREHYDRATION_BODY\n"
            "## Unselected detail\nUNSELECTED_BODY\n")
        for name in set(ACTIVATION_FILES.values()):
            self.write(f"_common/{name}", f"# {name}\nACTIVITY_BODY_{name}\n")
        self.write("_common/HANDOFF.md", "# Handoff\n## Session Durability Principle\nREHYDRATE_CURRENT_STATE\n"
                   "## Completed vs Verified\nVERIFY_CURRENT_EVIDENCE\n")
        self.write("_common/PROJECT_LOCAL_SKILLS.md", "# Local registry\nLOCAL_REGISTRY_BODY\n")
        skill = "---\nname: demo\ndescription: fixture discovery\n---\n# Demo\nPRIVATE_SKILL_BODY\n"
        self.write("demo/SKILL.md", skill)
        self.write("other/SKILL.md", "---\nname: other\ndescription: other fixture\n---\n# Other\n")
        self.guide = "# Guide\n## One\nfirst\n### Nested\nsecond\n## Two\nthird\n"
        self.write("demo/reference/guide.md", self.guide)
        self.write(".claude/skills/local/SKILL.md", "---\nname: local\ndescription: local fixture\n---\n# Local\nLOCAL_BODY\n")
        self.write(".agents/skills/local/SKILL.md", (self.repo / ".claude/skills/local/SKILL.md").read_bytes())
        (self.repo / "demo/_common").symlink_to("../_common", target_is_directory=True)

    def write(self, relative, value):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value.encode("utf-8") if isinstance(value, str) else value)
        return path

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(self.repo), *args],
                                cwd=self.workspace, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stdout + result.stderr)
        stream = result.stderr if code == 2 else result.stdout
        self.assertEqual(result.stdout if code == 2 else result.stderr, "")
        try:
            value = json.loads(stream)
        except json.JSONDecodeError:
            self.fail(f"command did not return one JSON value: {stream!r}")
        self.assertIsInstance(value, dict)
        if code == 2:
            self.assertEqual(value["status"], "error")
            self.assertTrue(value["error"])
        return value

    def read(self, path="demo/reference/guide.md", *args, code=0):
        return self.cli("read", path, *args, code=code)

    def state_path(self, session="session-1"):
        return self.repo / ".agents/context" / f"{session}.json"

    def live_read(self, path="demo/reference/guide.md", *args, context="live-1", code=0):
        return self.read(path, "--session", "session-1", "--context", context, *args, code=code)

    def assert_source(self, result, relative, body):
        source = (self.repo / relative).read_bytes()
        self.assertEqual(result["path"], relative)
        self.assertEqual(result["body"], body)
        self.assertEqual(result["body_utf8_bytes"], len(body.encode("utf-8")))
        self.assertEqual(result["source_utf8_bytes"], len(source))
        self.assertEqual(result["sha256"], hashlib.sha256(source).hexdigest())
        self.assertIsNone(result["tokens"])


class ReadTests(ContextFixture):
    def test_full_read_preserves_unicode_and_measures_source_bytes(self):
        body = "# 日本語\nが・🙂・é\n末尾"
        self.write("demo/reference/unicode.md", body)
        result = self.read("demo/reference/unicode.md")
        self.assert_source(result, "demo/reference/unicode.md", body)
        self.assertTrue(result["complete"])
        self.assertIsNone(result["next_start_line"])
        self.assertEqual((result["start_line"], result["end_line"]), (1, 3))

    def test_exact_section_keeps_children_and_stops_before_peer(self):
        result = self.read("demo/reference/guide.md", "--section", "One")
        self.assert_source(result, "demo/reference/guide.md", "## One\nfirst\n### Nested\nsecond\n")
        self.assertEqual((result["start_line"], result["end_line"]), (2, 5))

    def test_fenced_and_commented_headings_do_not_create_duplicates(self):
        selected = ("## Selected\nvisible\n```md\n## Selected\n```\n"
                    "<!--\n## Selected\n~~~\n-->\n### Child\nchild body\n")
        self.write("demo/reference/markup.md", "# Root\n" + selected + "## Next\nnext body\n")
        result = self.read("demo/reference/markup.md", "--section", "Selected")
        self.assertEqual(result["body"], selected)
        self.assertNotIn("next body", result["body"])

    def test_inline_literal_comment_marker_does_not_hide_real_heading(self):
        self.write("demo/reference/markup.md", "Example `<!-- literal`\n## Live\nbody\n## Next\nafter\n")
        self.assertEqual(self.read("demo/reference/markup.md", "--section", "Live")["body"], "## Live\nbody\n")

    def test_duplicate_heading_requires_an_explicit_line_range(self):
        self.write("demo/reference/repeat.md", "## Same\nfirst\n## Same\nsecond\n")
        error = self.read("demo/reference/repeat.md", "--section", "Same", code=2)
        self.assertIn("exactly once", error["error"])
        self.assertEqual(self.read("demo/reference/repeat.md", "--start-line", "3", "--end-line", "4")["body"], "## Same\nsecond\n")

    def test_absent_heading_returns_structured_error(self):
        self.assertIn("exactly once", self.read("demo/reference/guide.md", "--section", "Missing", code=2)["error"])

    def test_crlf_is_preserved_in_body_and_hash(self):
        raw = b"# Root\r\n## Selected\r\nbody\r\n## Next\r\n"
        self.write("demo/reference/crlf.md", raw)
        result = self.read("demo/reference/crlf.md", "--section", "Selected")
        self.assert_source(result, "demo/reference/crlf.md", "## Selected\r\nbody\r\n")

    def test_unicode_separators_do_not_change_physical_line_ranges(self):
        for separator in ("\v", "\f", "\x85", "\u2028", "\u2029", "\r"):
            with self.subTest(separator=repr(separator)):
                line = f"left{separator}right\n"
                self.write("demo/reference/physical.md", "## First\n" + line + "## Second\nneeded\n")
                self.assertEqual(self.read("demo/reference/physical.md", "--start-line", "2", "--end-line", "2")["body"], line)
                result = self.read("demo/reference/physical.md", "--section", "Second")
                self.assertEqual((result["start_line"], result["body"]), (3, "## Second\nneeded\n"))

    def test_inclusive_range_can_end_at_last_unterminated_line(self):
        self.write("demo/reference/end.md", "one\ntwo\nthree")
        result = self.read("demo/reference/end.md", "--start-line", "2", "--end-line", "3")
        self.assertEqual(result["body"], "two\nthree")
        self.assertTrue(result["complete"])

    def test_invalid_ranges_and_mixed_selectors_fail(self):
        for args in (("--start-line", "0"), ("--end-line", "99"),
                     ("--start-line", "4", "--end-line", "2"),
                     ("--section", "One", "--start-line", "2")):
            with self.subTest(args=args):
                self.read("demo/reference/guide.md", *args, code=2)

    def test_empty_file_has_empty_complete_body_but_no_valid_line_one(self):
        self.write("demo/reference/empty.md", "")
        result = self.read("demo/reference/empty.md")
        self.assertEqual((result["body"], result["start_line"], result["end_line"]), ("", 1, 0))
        self.assertTrue(result["complete"])
        self.read("demo/reference/empty.md", "--start-line", "1", "--end-line", "1", code=2)

    def test_byte_limit_keeps_utf8_lines_intact_and_reports_continuation(self):
        body = "あ\n😀\n尾"
        self.write("demo/reference/limited.md", body)
        first = self.read("demo/reference/limited.md", "--max-bytes", "4")
        second = self.read("demo/reference/limited.md", "--max-bytes", "5", "--start-line", str(first["next_start_line"]))
        third = self.read("demo/reference/limited.md", "--max-bytes", "5", "--start-line", str(second["next_start_line"]))
        self.assertEqual([first["body"], second["body"], third["body"]], ["あ\n", "😀\n", "尾"])
        self.assertEqual(first["requested_end_line"], 3)
        self.assertFalse(first["complete"])
        self.assertTrue(third["complete"])
        self.assertEqual(first["body"] + second["body"] + third["body"], body)

    def test_oversized_first_line_errors_instead_of_returning_false_success(self):
        self.write("demo/reference/long.md", "日本語" * 30 + "\n")
        error = self.read("demo/reference/long.md", "--max-bytes", "8", code=2)
        self.assertIn("exceeds --max-bytes", error["error"])

    def test_invalid_byte_limits_fail(self):
        for limit in ("0", "-1", "1048577"):
            with self.subTest(limit=limit):
                self.read("demo/reference/guide.md", "--max-bytes", limit, code=2)

    def test_missing_directory_binary_and_external_sources_are_not_read(self):
        self.write("demo/reference/binary.md", b"\xff\xfe")
        outside = self.workspace / "outside.md"
        outside.write_text("OUTSIDE_PRIVATE_BODY\n")
        (self.repo / "demo/reference/external.md").symlink_to(outside)
        for path in ("missing.md", "demo/reference", "demo/reference/binary.md", str(outside), "../outside.md", "demo/reference/external.md"):
            with self.subTest(path=path):
                result = self.read(path, code=2)
                self.assertNotIn("OUTSIDE_PRIVATE_BODY", json.dumps(result))

    def test_history_and_dependency_paths_are_rejected_even_through_aliases(self):
        for name in (".git", ".archive", "node_modules", ".venv", "__pycache__"):
            with self.subTest(directory=name):
                self.write(f"{name}/old.md", "OLD_BODY\n")
                alias = self.repo / f"demo/reference/{name.strip('.')}-alias.md"
                alias.symlink_to(f"../../{name}/old.md")
                for path in (f"{name}/old.md", str(alias)):
                    error = self.read(path, code=2)
                    self.assertIn("not live sources", error["error"])


class ExposureTests(ContextFixture):
    def test_same_live_context_suppresses_only_repeated_exposure(self):
        first, second = self.live_read(), self.live_read()
        self.assertEqual((first["status"], second["status"]), ("read", "unchanged"))
        self.assertEqual(second["sha256"], first["sha256"])
        self.assertIsNone(second["body"])
        self.assertEqual(second["body_utf8_bytes"], 0)
        self.assertEqual(second["exposure"], "metadata_only")

    def test_session_without_live_context_never_suppresses(self):
        for _ in range(2):
            result = self.read("demo/reference/guide.md", "--session", "session-1")
            self.assertEqual(result["status"], "read")
            self.assertEqual(result["body"], self.guide)

    def test_distinct_live_contexts_receive_the_body(self):
        self.live_read(context="first")
        result = self.live_read(context="second")
        self.assertEqual(result["status"], "read")
        self.assertEqual(result["body"], self.guide)

    def test_refresh_reexposes_unchanged_source_in_the_same_context(self):
        self.live_read()
        self.assertEqual(self.live_read()["status"], "unchanged")
        self.assertEqual(self.live_read("demo/reference/guide.md", "--refresh")["body"], self.guide)
        self.assertEqual(self.live_read()["status"], "unchanged")

    def test_source_content_change_invalidates_previous_exposure(self):
        first = self.live_read()
        changed = self.guide.replace("first", "fresh")
        self.write("demo/reference/guide.md", changed)
        second = self.live_read()
        self.assertEqual(second["status"], "read")
        self.assertEqual(second["body"], changed)
        self.assertNotEqual(first["sha256"], second["sha256"])

    def test_partial_read_does_not_mark_unread_tail_as_exposed(self):
        self.write("demo/reference/pages.md", "one\ntwo\nthree\n")
        first = self.live_read("demo/reference/pages.md", "--max-bytes", "4")
        repeat = self.live_read("demo/reference/pages.md", "--max-bytes", "4")
        tail = self.live_read("demo/reference/pages.md", "--start-line", str(first["next_start_line"]))
        self.assertEqual((first["body"], repeat["status"], tail["body"]), ("one\n", "unchanged", "two\nthree\n"))
        self.assertFalse(repeat["complete"])
        self.assertEqual(repeat["next_start_line"], 2)

    def test_internal_file_aliases_share_canonical_identity(self):
        alias = self.repo / "demo/reference/alias.md"
        alias.symlink_to("guide.md")
        first = self.live_read()
        second = self.live_read("demo/reference/alias.md")
        self.assertEqual(second["path"], first["path"])
        self.assertEqual(second["status"], "unchanged")

    def test_identical_project_local_mirror_uses_the_canonical_identity(self):
        first = self.live_read(".agents/skills/local/SKILL.md")
        second = self.live_read(".claude/skills/local/SKILL.md")
        self.assertEqual(first["path"], ".claude/skills/local/SKILL.md")
        self.assertEqual(second["status"], "unchanged")

    def test_changed_mirror_is_not_suppressed_as_the_canonical_file(self):
        self.live_read(".claude/skills/local/SKILL.md")
        self.write(".agents/skills/local/SKILL.md", "# Diverged mirror\nDIFFERENT_BODY\n")
        result = self.live_read(".agents/skills/local/SKILL.md")
        self.assertEqual(result["status"], "read")
        self.assertEqual(result["path"], ".agents/skills/local/SKILL.md")
        self.assertIn("DIFFERENT_BODY", result["body"])

    def test_ledger_records_hashes_and_exposure_without_source_bodies(self):
        secret = "UNIQUE_CONTENT_SHOULD_NOT_ENTER_LEDGER"
        self.write("demo/reference/private.md", secret + "\n")
        self.live_read("demo/reference/private.md")
        raw = self.state_path().read_text()
        self.assertNotIn(secret, raw)
        state = json.loads(raw)
        self.assertEqual(state["sources"]["demo/reference/private.md"], hashlib.sha256((secret + "\n").encode()).hexdigest())
        self.assertTrue(state["events"])
        self.assertFalse(any("body" in event for event in state["events"]))

    def test_resume_reports_source_validity_and_invalidates_all_prior_exposure(self):
        self.live_read()
        self.write("demo/reference/changed.md", "before\n")
        self.live_read("demo/reference/changed.md")
        self.write("demo/reference/deleted.md", "gone\n")
        self.live_read("demo/reference/deleted.md")
        self.write("demo/reference/changed.md", "after\n")
        (self.repo / "demo/reference/deleted.md").unlink()
        result = self.cli("resume", "--session", "session-1")
        self.assertEqual({item["path"]: item["validity"] for item in result["sources"]}, {
            "demo/reference/guide.md": "unchanged", "demo/reference/changed.md": "changed", "demo/reference/deleted.md": "unavailable"})
        self.assertFalse(result["body_reinjected"])
        self.assertFalse(any("body" in item for item in result["sources"]))
        self.assertEqual(json.loads(self.state_path().read_text())["seen"], {})
        self.assertEqual(self.live_read()["status"], "read")

    def test_session_and_context_identifiers_are_validated(self):
        for session in ("../escape", "space name", "日本語", "a" * 81):
            with self.subTest(session=session):
                self.read("demo/reference/guide.md", "--session", session, code=2)
        for context in ("../escape", "space name", "日本語", "a" * 81):
            with self.subTest(context=context):
                self.live_read(context=context, code=2)
        self.read("demo/reference/guide.md", "--context", "valid-but-no-session", code=2)
        self.assertFalse(self.state_path().exists())

    def test_corrupt_session_is_preserved_and_lock_is_released(self):
        base = {"schema_version": 1, "seen": {}, "sources": {}, "events": []}
        invalid = ["{broken", "[]", json.dumps({**base, "schema_version": 2}),
                   json.dumps({**base, "seen": []}), json.dumps({**base, "sources": []}),
                   json.dumps({**base, "events": {}}), json.dumps({**base, "seen": {"live-1": "bad"}})]
        for raw in invalid:
            with self.subTest(raw=raw):
                self.write(".agents/context/session-1.json", raw)
                self.live_read(code=2)
                self.assertEqual(self.state_path().read_text(), raw)
                self.assertFalse(self.state_path().with_suffix(".lock").exists())

    def test_corrupt_source_ledger_makes_resume_fail_without_rewriting_it(self):
        raw = json.dumps({"schema_version": 1, "seen": {}, "sources": {"demo/reference/guide.md": 42}, "events": []})
        self.write(".agents/context/session-1.json", raw)
        self.cli("resume", "--session", "session-1", code=2)
        self.assertEqual(self.state_path().read_text(), raw)

    def test_existing_lock_is_not_removed_by_a_competing_reader(self):
        self.live_read()
        before = self.state_path().read_bytes()
        lock = self.state_path().with_suffix(".lock")
        lock.write_text("active reader\n")
        error = self.live_read(code=2)
        self.assertIn("locked", error["error"])
        self.assertEqual(lock.read_text(), "active reader\n")
        self.assertEqual(self.state_path().read_bytes(), before)

    def test_session_state_symlink_is_rejected_without_touching_target(self):
        outside = self.workspace / "outside-state.json"
        outside.write_text("DO_NOT_MODIFY")
        self.state_path().parent.mkdir(parents=True)
        self.state_path().symlink_to(outside)
        self.assertIn("symlink", self.live_read(code=2)["error"])
        self.assertEqual(outside.read_text(), "DO_NOT_MODIFY")

    def test_session_directory_symlink_is_rejected(self):
        outside = self.workspace / "outside-context"
        outside.mkdir()
        (self.repo / ".agents/context").symlink_to(outside, target_is_directory=True)
        self.assertIn("symlink", self.live_read(code=2)["error"])
        self.assertEqual(list(outside.iterdir()), [])

    def test_agents_directory_symlink_cannot_redirect_session_writes(self):
        outside = self.workspace / "outside-agents"
        outside.mkdir()
        shutil.rmtree(self.repo / ".agents")
        (self.repo / ".agents").symlink_to(outside, target_is_directory=True)
        self.assertIn("symlink", self.live_read(code=2)["error"])
        self.assertEqual(list(outside.iterdir()), [])


class ActivationTests(ContextFixture):
    def test_execute_selector_returns_metadata_without_bodies_or_optional_contracts(self):
        result = self.cli("select", "--skill", "demo")
        self.assertEqual(result["status"], "selected")
        self.assertEqual({(row["path"], row["section"]) for row in result["sources"]}, {
            ("demo/SKILL.md", None), ("_common/OPERATIONAL.md", "Pre-Execution Planning"),
            *(("_common/OPERATIONAL.md", title) for title in CORE_SECTIONS)})
        for row in result["sources"]:
            self.assertEqual(row["exposure"], "metadata_only")
            self.assertNotIn("body", row)
            self.assertEqual(row["sha256"], hashlib.sha256((self.repo / row["path"]).read_bytes()).hexdigest())
        rendered = json.dumps(result)
        for sentinel in ("PRIVATE_SKILL_BODY", "CORE_BODY", "UNSELECTED_BODY", "ACTIVITY_BODY"):
            self.assertNotIn(sentinel, rendered)
        self.assertFalse(self.state_path().parent.exists())

    def test_each_activity_activates_its_source_once(self):
        for activity, filename in ACTIVATION_FILES.items():
            with self.subTest(activity=activity):
                result = self.cli("select", "--skill", "demo", "--activity", activity, "--activity", activity)
                references = [(item["path"], item["section"]) for item in result["sources"]]
                self.assertEqual(len(references), len(set(references)))
                self.assertIn((f"_common/{filename}", None), references)

    def test_resume_activation_names_only_the_needed_handoff_sections(self):
        result = self.cli("select", "--skill", "demo", "--activity", "resume")
        references = {(item["path"], item["section"]) for item in result["sources"]}
        self.assertIn(("_common/HANDOFF.md", "Session Durability Principle"), references)
        self.assertIn(("_common/HANDOFF.md", "Completed vs Verified"), references)
        self.assertIn(("_common/OPERATIONAL.md", "Post-Handoff Rehydration"), references)
        self.assertNotIn(("_common/HANDOFF.md", None), references)

    def test_project_local_selection_includes_its_availability_registry(self):
        result = self.cli("select", "--skill", "local")
        paths = {item["path"] for item in result["sources"]}
        self.assertIn(".claude/skills/local/SKILL.md", paths)
        self.assertIn("_common/PROJECT_LOCAL_SKILLS.md", paths)

    def test_missing_invalid_and_external_skill_names_are_rejected(self):
        outside = self.workspace / "foreign"
        outside.mkdir()
        (outside / "SKILL.md").write_text("# Foreign\n")
        (self.repo / "foreign").symlink_to(outside, target_is_directory=True)
        for name in ("missing", "../demo", "demo/SKILL.md", "foreign"):
            with self.subTest(name=name):
                self.cli("select", "--skill", name, code=2)

    def test_valid_activation_fixture_passes_check(self):
        result = self.cli("check")
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["errors"], [])

    def test_missing_activity_file_is_named_by_failing_check(self):
        for filename in set(ACTIVATION_FILES.values()):
            with self.subTest(filename=filename):
                path = self.repo / "_common" / filename
                original = path.read_bytes()
                path.unlink()
                try:
                    result = self.cli("check", code=1)
                    self.assertEqual(result["status"], "failed")
                    self.assertTrue(any(item["path"] == f"_common/{filename}" for item in result["errors"]))
                finally:
                    path.write_bytes(original)

    def test_missing_local_availability_registry_fails_activation_check(self):
        (self.repo / "_common/PROJECT_LOCAL_SKILLS.md").unlink()
        result = self.cli("check", code=1)
        self.assertTrue(any(item["path"] == "_common/PROJECT_LOCAL_SKILLS.md" for item in result["errors"]))
        self.cli("select", "--skill", "local", code=2)

    def test_missing_or_duplicate_core_heading_fails_check_and_selection(self):
        path = self.repo / "_common/OPERATIONAL.md"
        original = path.read_text()
        for broken in (original.replace("## Completion Contract", "## Wrong heading"),
                       original + "## Completion Contract\nambiguous\n"):
            with self.subTest(broken=broken):
                path.write_text(broken)
                result = self.cli("check", code=1)
                self.assertTrue(any(item["section"] == "Completion Contract" for item in result["errors"]))
                self.cli("select", "--skill", "demo", code=2)
        path.write_text(original)

    def test_missing_conditional_section_fails_check_and_matching_selection(self):
        path = self.repo / "_common/OPERATIONAL.md"
        original = path.read_text()
        for activity, heading in (("execute", "Pre-Execution Planning"), ("resume", "Post-Handoff Rehydration")):
            with self.subTest(activity=activity):
                path.write_text(original.replace(f"## {heading}", "## Missing conditional fixture"))
                result = self.cli("check", code=1)
                self.assertTrue(any(item["section"] == heading for item in result["errors"]))
                self.cli("select", "--skill", "demo", "--activity", activity, code=2)
        path.write_text(original)


class SearchTests(ContextFixture):
    def test_task_reference_search_covers_selected_skill_and_shared_sources(self):
        self.write("demo/reference/needed.md", "# Required\n## Migration\nFindNeedle rollback detail\n")
        self.write("_common/needed.md", "# Shared\nFindNeedle common detail\n")
        self.write("other/reference/unrelated.md", "FindNeedle other skill\n")
        result = self.cli("search", "findneedle", "--skill", "demo")
        self.assertEqual({item["path"] for item in result["matches"]}, {"demo/reference/needed.md", "_common/needed.md"})
        item = next(item for item in result["matches"] if item["path"].startswith("demo/"))
        self.assertEqual((item["section"], item["line"]), ("Migration", 3))
        full = self.read(item["path"], "--start-line", str(item["start_line"]), "--end-line", str(item["end_line"]))
        self.assertIn("rollback detail", full["body"])

    def test_unicode_casefold_and_physical_lines_are_used_with_raw_source_hash(self):
        raw = "# 日本語\r\n## Search\r\nleft\u2028Straße\r\n".encode()
        self.write("demo/reference/casefold.md", raw)
        result = self.cli("search", "STRASSE", "--skill", "demo")
        self.assertEqual(result["total_matches"], 1)
        item = result["matches"][0]
        self.assertEqual((item["line"], item["section"]), (3, "Search"))
        self.assertEqual(item["sha256"], hashlib.sha256(raw).hexdigest())

    def test_global_search_includes_canonical_local_skill_once(self):
        result = self.cli("search", "LOCAL_BODY")
        self.assertEqual([item["path"] for item in result["matches"]], [".claude/skills/local/SKILL.md"])

    def test_search_limit_reports_omitted_matches_and_excerpt_truncation(self):
        self.write("demo/reference/many.md", "# Many\n" + ("NEEDLE " + "x" * 1800 + "\n") * 4)
        result = self.cli("search", "needle", "--skill", "demo", "--limit", "2")
        self.assertEqual((len(result["matches"]), result["total_matches"], result["omitted_matches"]), (2, 4, 2))
        for item in result["matches"]:
            self.assertTrue(item["excerpt_truncated"])
            self.assertLessEqual(len(item["excerpt"]), 1600)

    def test_no_match_and_invalid_query_limits_are_explicit(self):
        result = self.cli("search", "NO_MATCH_SENTINEL")
        self.assertEqual((result["matches"], result["total_matches"], result["omitted_matches"]), ([], 0, 0))
        self.cli("search", "  ", code=2)
        for limit in ("0", "101", "-1"):
            self.cli("search", "fixture", "--limit", limit, code=2)

    def test_external_packages_file_links_and_internal_history_aliases_are_excluded(self):
        needle = "HISTORY_ONLY_NEEDLE"
        for relative in ("docs/evaluation/old.md", "docs/evidence/old.md", ".agents/JOURNAL.md",
                         ".archive/retired/SKILL.md", "demo/node_modules/dependency/old.md", "_common/.git/old.md"):
            self.write(relative, needle + "\n")
        (self.repo / "demo/reference/evaluation-alias.md").symlink_to("../../docs/evaluation/old.md")
        (self.repo / "demo/reference/journal-alias.md").symlink_to("../../.agents/JOURNAL.md")
        outside = self.workspace / "foreign"
        outside.mkdir()
        (outside / "SKILL.md").write_text(needle + "\n")
        (self.repo / "foreign").symlink_to(outside, target_is_directory=True)
        (self.repo / "demo/reference/external.md").symlink_to(outside / "SKILL.md")
        result = self.cli("search", needle)
        self.assertEqual(result["matches"], [])
        self.assertEqual(result["total_matches"], 0)

    def test_internal_alias_does_not_duplicate_search_matches(self):
        self.write("_common/unique.md", "UNIQUE_SEARCH_NEEDLE\n")
        (self.repo / "demo/reference/common-alias.md").symlink_to("../../_common/unique.md")
        result = self.cli("search", "UNIQUE_SEARCH_NEEDLE", "--skill", "demo")
        self.assertEqual(result["total_matches"], 1)
        self.assertEqual(result["matches"][0]["path"], "_common/unique.md")


class LoadTests(ContextFixture):
    def load(self, *args, code=0):
        return self.cli("load", "--skill", "demo", "--session", "session-1", "--context", "live-1", *args, code=code)

    def test_batch_load_reads_selected_sources_without_unselected_detail(self):
        result = self.load()
        self.assertEqual(result["status"], "loaded")
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["sources"]), 5)
        self.assertEqual(result["body_utf8_bytes"], sum(row["body_utf8_bytes"] for row in result["sources"]))
        bodies = "".join(row["body"] for row in result["sources"])
        self.assertIn("PRIVATE_SKILL_BODY", bodies)
        self.assertIn("CORE_BODY_2", bodies)
        self.assertIn("EXECUTION_PLANNING_BODY", bodies)
        self.assertNotIn("UNSELECTED_BODY", bodies)

    def test_batch_load_deduplicates_and_refresh_reexposes_each_source(self):
        first, repeat = self.load(), self.load()
        self.assertEqual(repeat["body_utf8_bytes"], 0)
        self.assertTrue(all(row["status"] == "unchanged" and row["body"] is None for row in repeat["sources"]))
        refresh = self.load("--refresh")
        self.assertEqual([row["body"] for row in refresh["sources"]], [row["body"] for row in first["sources"]])
        self.assertTrue(all(row["status"] == "read" for row in refresh["sources"]))

    def test_batch_load_shares_exposure_identity_with_manual_read(self):
        self.live_read("demo/SKILL.md")
        result = self.load()
        skill = next(row for row in result["sources"] if row["path"] == "demo/SKILL.md")
        self.assertEqual(skill["status"], "unchanged")
        self.assertIsNone(skill["body"])
        self.assertTrue(all(row["status"] == "read" for row in result["sources"] if row is not skill))

    def test_explicit_include_follows_required_sources_and_reads_only_requested_file(self):
        self.write("demo/reference/chosen.md", "# Chosen\nEXPLICIT_REFERENCE_BODY\n")
        self.write("demo/reference/unselected.md", "UNSELECTED_REFERENCE_BODY\n")
        result = self.load("--include", "demo/reference/chosen.md")
        self.assertEqual(len(result["sources"]), 6)
        self.assertEqual(result["sources"][-1]["path"], "demo/reference/chosen.md")
        self.assertEqual(result["sources"][-1]["body"], "# Chosen\nEXPLICIT_REFERENCE_BODY\n")
        self.assertNotIn("UNSELECTED_REFERENCE_BODY", json.dumps(result))
        self.assertEqual(result["body_utf8_bytes"], sum(row["body_utf8_bytes"] for row in result["sources"]))

    def test_include_deduplicates_internal_aliases_mirrors_and_already_selected_files(self):
        result = self.load("--include", "demo/_common/PROJECT_LOCAL_SKILLS.md",
                           "--include", "_common/PROJECT_LOCAL_SKILLS.md",
                           "--include", "demo/SKILL.md", "--include", "demo/SKILL.md",
                           "--include", ".agents/skills/local/SKILL.md",
                           "--include", ".claude/skills/local/SKILL.md")
        self.assertEqual(len(result["sources"]), 7)
        self.assertEqual([row["path"] for row in result["sources"][-2:]],
                         ["_common/PROJECT_LOCAL_SKILLS.md", ".claude/skills/local/SKILL.md"])
        self.assertEqual(sum(row["path"] == "demo/SKILL.md" for row in result["sources"]), 1)

    def test_full_file_include_does_not_replace_required_sections_when_truncated(self):
        result = self.load("--include", "_common/OPERATIONAL.md", "--max-bytes", "64")
        self.assertEqual(len(result["sources"]), 6)
        included = result["sources"][-1]
        self.assertEqual((included["path"], included["start_line"]), ("_common/OPERATIONAL.md", 1))
        self.assertFalse(included["complete"])
        self.assertNotIn("CORE_BODY_2", included["body"])
        self.assertTrue(any("CORE_BODY_2" in row["body"] for row in result["sources"][:-1]))
        self.assertFalse(result["complete"])

    def test_included_source_uses_same_live_context_change_and_refresh_rules(self):
        self.write("demo/reference/chosen.md", "before\n")
        self.load("--include", "demo/reference/chosen.md")
        repeat = self.load("--include", "demo/reference/chosen.md")
        self.assertTrue(all(row["status"] == "unchanged" for row in repeat["sources"]))
        self.write("demo/reference/chosen.md", "after\n")
        changed = self.load("--include", "demo/reference/chosen.md")
        self.assertEqual(changed["sources"][-1]["body"], "after\n")
        self.assertTrue(all(row["status"] == "unchanged" for row in changed["sources"][:-1]))
        refresh = self.load("--include", "demo/reference/chosen.md", "--refresh")
        self.assertTrue(all(row["status"] == "read" for row in refresh["sources"]))

    def test_invalid_include_keeps_ledger_unchanged_and_enforces_source_boundaries(self):
        self.live_read()
        before = self.state_path().read_bytes()
        outside = self.workspace / "outside.md"
        outside.write_text("EXTERNAL_BODY\n")
        (self.repo / "demo/reference/external.md").symlink_to(outside)
        for include in ("missing.md", "demo/reference/external.md"):
            with self.subTest(include=include):
                result = self.load("--include", include, code=2)
                self.assertNotIn("EXTERNAL_BODY", json.dumps(result))
                self.assertEqual(self.state_path().read_bytes(), before)

    def test_oversized_included_line_does_not_commit_other_batch_reads(self):
        self.live_read()
        before = self.state_path().read_bytes()
        self.write("demo/reference/large.md", "X" * 200 + "\n")
        self.load("--include", "demo/reference/large.md", "--max-bytes", "128", code=2)
        self.assertEqual(self.state_path().read_bytes(), before)

    def test_parse_reuse_does_not_hide_source_changes_between_selection_and_read(self):
        spec = importlib.util.spec_from_file_location("context_reuse_fixture", SCRIPT)
        context = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(context)
        original_select = context.select
        updated = "# Updated before read\n" + (self.repo / "_common/OPERATIONAL.md").read_text()

        def select_then_change(*args, **kwargs):
            result = original_select(*args, **kwargs)
            self.write("_common/OPERATIONAL.md", updated)
            return result

        args = argparse.Namespace(skill="demo", activity=["execute"], include=[], max_bytes=32768,
                                  session=None, context=None, refresh=False)
        with mock.patch.object(context, "select", side_effect=select_then_change):
            result = context.load_sources(self.repo, args)
        operational = [row for row in result["sources"] if row["path"] == "_common/OPERATIONAL.md"]
        self.assertTrue(all(row["sha256"] == hashlib.sha256(updated.encode()).hexdigest() for row in operational))
        first = next(row for row in operational if "CORE_BODY_0" in row["body"])
        self.assertEqual((first["start_line"], first["body"]), (3, "## Contract Precedence\nCORE_BODY_0\n"))

    def test_batch_load_partial_sources_report_readable_continuations(self):
        body = "# Demo\n" + "".join(f"line {i}: payload content\n" for i in range(15))
        self.write("demo/SKILL.md", body)
        result = self.load("--max-bytes", "64")
        self.assertFalse(result["complete"])
        partial = next(row for row in result["sources"] if row["path"] == "demo/SKILL.md")
        self.assertFalse(partial["complete"])
        self.assertLessEqual(partial["body_utf8_bytes"], 64)
        continuation = self.live_read("demo/SKILL.md", "--start-line", str(partial["next_start_line"]),
                                      "--end-line", str(partial["requested_end_line"]))
        self.assertEqual(partial["body"] + continuation["body"], body)

    def test_batch_failure_does_not_commit_partial_exposure_to_ledger(self):
        self.live_read()
        before = self.state_path().read_bytes()
        self.write("_common/GIT_GUIDELINES.md", "X" * 600 + "\n")
        self.load("--activity", "commit", "--max-bytes", "128", code=2)
        self.assertEqual(self.state_path().read_bytes(), before)
        self.assertFalse(self.state_path().with_suffix(".lock").exists())

    def test_missing_batch_activation_source_does_not_create_a_ledger(self):
        (self.repo / "_common/GIT_GUIDELINES.md").unlink()
        self.load("--activity", "commit", code=2)
        self.assertFalse(self.state_path().exists())


if __name__ == "__main__":
    unittest.main()
