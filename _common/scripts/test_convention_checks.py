#!/usr/bin/env python3
"""Watch the repository-convention checks fail, and prove no documented rule lacks such a test."""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import test_checkers
from test_checkers import CheckerCase, SCRIPTS

setUpModule = test_checkers.setUpModule
tearDownModule = test_checkers.tearDownModule

HERE = Path(__file__).resolve().parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


commits = load("lint-commits")
credentials = load("lint-credentials")
oracle = load("routing-oracle")
NAMES = {"Builder", "Scout"}


class TestCommitMessages(unittest.TestCase):
    def rules(self, message: str) -> list[str]:
        return [finding.split(":")[0] for finding in commits.check_message(message, NAMES)]

    def test_conforming_messages_pass(self):
        for message in (
            "feat(profile): add user profile editing",
            "feat(magi)!: drop the legacy verdict format",
            "docs(skills): refresh guidance for current models (#71)",
            "fix: x\n\nThe session timeout was wrong.\n\nCo-Authored-By: Ada <ada@example.invalid>",
            "Merge branch 'main' into topic",
            'Revert "feat: a change whose original subject was already near the limit"',
        ):
            with self.subTest(message=message):
                self.assertEqual(self.rules(message), [])

    def test_a_subject_outside_conventional_commits_fails(self):
        """GC-1."""
        for message in ("update docs", "feature: add x", "feat add x", "feat(): add x", "feat: "):
            with self.subTest(message=message):
                self.assertIn("GC-1", self.rules(message))

    def test_a_subject_over_fifty_characters_fails(self):
        """GC-2."""
        self.assertEqual(self.rules("feat: " + "x" * 44), [])
        self.assertEqual(self.rules("feat: " + "x" * 45), ["GC-2"])
        self.assertEqual(self.rules("feat: " + "x" * 45 + " (#7)"), ["GC-2"])

    def test_tool_metadata_in_the_body_fails(self):
        """GC-3."""
        for line in (
            "Claude-Session: https://claude.ai/code/session_01ABC",
            "Co-authored-by: Claude <noreply@anthropic.com>",
            "Co-Authored-By: Codex <codex@openai.com>",
            "\U0001f916 Generated with [Claude Code](https://claude.com/claude-code)",
        ):
            with self.subTest(line=line):
                self.assertEqual(self.rules(f"fix: x\n\nWhy.\n\n{line}\n"), ["GC-3"])

    def test_a_skill_as_the_actor_fails(self):
        """GC-4."""
        self.assertEqual(self.rules("feat: Builder implements user validation"), ["GC-4"])
        self.assertEqual(self.rules("feat(builder): add user validation"), [])

    def test_the_installed_hook_blocks_the_commit(self):
        with tempfile.TemporaryDirectory(prefix="commit-msg-") as temp:
            repo = Path(temp)
            scripts = repo / "_common" / "scripts"
            scripts.mkdir(parents=True)
            for name in ("lint-commits.py", "_corpus.py"):
                (scripts / name).write_text((HERE / name).read_text())
            (repo / "Makefile").write_text((HERE.parents[1] / "Makefile").read_text())
            env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "MAKE", "MFLAGS"))}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

            def run(*args: str) -> subprocess.CompletedProcess:
                return subprocess.run(args, cwd=repo, env=env, capture_output=True, text=True)

            run("git", "init", "--quiet")
            run("git", "config", "user.name", "T")
            run("git", "config", "user.email", "t@example.invalid")
            installed = run("make", "--no-print-directory", "hooks")
            self.assertEqual(installed.returncode, 0, installed.stderr)
            (repo / ".git" / "hooks" / "pre-commit").unlink()
            refused = run("git", "commit", "--allow-empty", "-m", "updated stuff")
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("GC-1", refused.stdout + refused.stderr)
            accepted = run("git", "commit", "--allow-empty", "-m", "chore: create fixture")
            self.assertEqual(accepted.returncode, 0, accepted.stderr)
            base = run("git", "rev-parse", "HEAD").stdout.strip()
            (repo / ".git" / "hooks" / "commit-msg").unlink()
            run("git", "commit", "--allow-empty", "-m", "updated stuff")
            ranged = run(sys.executable, str(scripts / "lint-commits.py"), "--range", f"{base}..HEAD")
            self.assertEqual(ranged.returncode, 1)
            self.assertIn("GC-1", ranged.stdout)

    def test_a_custom_commit_msg_hook_is_preserved(self):
        with tempfile.TemporaryDirectory(prefix="commit-msg-") as temp:
            repo = Path(temp)
            (repo / "Makefile").write_text((HERE.parents[1] / "Makefile").read_text())
            env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "MAKE", "MFLAGS"))}
            subprocess.run(["git", "init", "--quiet"], cwd=repo, env=env, check=True)
            hook = repo / ".git" / "hooks" / "commit-msg"
            hook.parent.mkdir(exist_ok=True)
            hook.write_text("#!/bin/sh\nexit 0\n")
            result = subprocess.run(["make", "hooks"], cwd=repo, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(hook.read_text(), "#!/bin/sh\nexit 0\n")
            self.assertFalse((hook.parent / "pre-commit").exists())


class TestCredentials(unittest.TestCase):
    def scan(self, name: str, text: str) -> list[str]:
        with tempfile.TemporaryDirectory(prefix="credentials-") as temp:
            (Path(temp) / name).write_text(text)
            return credentials.findings(Path(temp))

    def test_a_live_credential_format_fails(self):
        """CR-1. Assembled at run time so this file does not match itself."""
        for value in ("AKIA" + "Q" * 16, "ghp_" + "a1" * 18, "sk-ant-" + "api03-" + "b" * 48,
                      "-----BEGIN " + "PRIVATE KEY-----\n" + "M" * 64):
            with self.subTest(value=value[:12]):
                found = self.scan("notes.md", f"first line\nkey: {value}\n")
                self.assertEqual(len(found), 1)
                self.assertTrue(found[0].startswith("CR-1: notes.md:2"), found)

    def test_documented_examples_pass(self):
        self.assertEqual(self.scan("notes.md", "AKIAIOSFODNN7EXAMPLE, ghp_xxx, -----BEGIN PRIVATE KEY-----\n...\n"), [])

    def test_a_login_file_fails(self):
        """CR-2."""
        self.assertEqual(self.scan("auth.json", "{}"), ["CR-2: auth.json is a login file"])


class TestRequiredLinks(CheckerCase):
    def test_a_code_writer_without_the_quality_contract_fails(self):
        """CD-7."""
        path = self._remember("zen/SKILL.md")
        path.write_text(path.read_text().replace("_common/CODE_QUALITY.md", "_common/VALUES.md"))
        self.expect_caught("lint-contracts.py", "zen/SKILL.md writes code", "--severity", "error")

    def test_a_skill_without_the_boundaries_contract_fails(self):
        """CD-7."""
        path = self._remember("scout/SKILL.md")
        path.write_text(path.read_text().replace("_common/BOUNDARIES.md", "_common/VALUES.md"))
        self.expect_caught("lint-contracts.py", "scout/SKILL.md does not name", "--severity", "error")

    def test_a_closed_gap_must_leave_the_list(self):
        """CD-7."""
        self.append("cue/SKILL.md", "\nSee `_common/CODE_QUALITY.md`.\n")
        self.expect_caught("lint-contracts.py", "remove it from CODE_QUALITY_GAPS", "--severity", "error")

    def test_a_new_contract_without_a_budget_fails(self):
        """CD-8."""
        contract = "# New\n\n> **Tier:** `domain`\n\n"
        self.write_new("_common/FIXTURE_GATE.md", contract)
        self.append("scout/SKILL.md", "\nSee `_common/FIXTURE_GATE.md`.\n")
        self.expect_caught("lint-contracts.py", "FIXTURE_GATE.md is new and lacks", "--severity", "error")
        budget = "- **Failure:** F3 a\n- **Effect:** b\n- **Owner:** c\n- **Removal:** {}\n"
        (self.repo / "_common/FIXTURE_GATE.md").write_text(contract + budget.format("[the observable condition]"))
        self.expect_caught("lint-contracts.py", "FIXTURE_GATE.md is new and lacks", "--severity", "error")
        (self.repo / "_common/FIXTURE_GATE.md").write_text(contract + budget.format("when X ships"))
        self.expect_clean("lint-contracts.py", "--severity", "error")

    def test_a_stale_budget_exemption_fails(self):
        """CD-8."""
        self.append("_common/scripts/unbudgeted.txt", "_common/NO_SUCH.md\n")
        self.expect_caught("lint-contracts.py", "`_common/NO_SUCH.md`, which does not exist", "--severity", "error")

    def test_a_skill_missing_from_a_roster_surface_fails(self):
        """CD-9."""
        for surface in ("README.md", "README_ja.md", "compass/reference/catalog.md",
                        "_common/SKILL_PACKS.md", "_common/BOUNDARIES.md"):
            with self.subTest(surface=surface):
                path = self._remember(surface)
                path.write_text(re.sub(r"(\*\*|`)omen(\*\*|`)", r"\1other\2", path.read_text(), flags=re.I))
                self.expect_caught("lint-contracts.py", f"{surface} does not list `omen`", "--severity", "error")
                self.tearDown()

    def test_a_missing_summary_marker_blocks(self):
        """H1, H2, H3, H4."""
        for marker, rule in (("CAPABILITIES_SUMMARY:", "H1"), ("COLLABORATION_PATTERNS:", "H2"),
                             ("PROJECT_AFFINITY:", "H3"), ("BIDIRECTIONAL_PARTNERS:", "H4")):
            with self.subTest(rule=rule):
                self.edit("zen/SKILL.md", marker, "RENAMED:")
                self.expect_caught("lint-frontmatter.py", rule, "--severity", "error")
                self.tearDown()

    def test_a_missing_required_section_blocks(self):
        """ST1."""
        self.edit("zen/SKILL.md", "## Boundaries", "## Limits")
        self.expect_caught("lint-frontmatter.py", "ST1", "--severity", "error")


class TestRulesWithoutAPriorFailingCase(CheckerCase):
    def test_a_skill_folder_that_is_not_kebab_case_fails(self):
        """N2."""
        source = (self.repo / "zen/SKILL.md").read_text()
        (self.repo / "Zen_Copy").mkdir()
        self.addCleanup((self.repo / "Zen_Copy").rmdir)
        self.write_new("Zen_Copy/SKILL.md", source)
        self.expect_caught("lint-frontmatter.py", "N2", "--severity", "error")

    def test_an_oversized_line_count_blocks(self):
        """S1."""
        self.append("zen/SKILL.md", "\nx" * 1001)
        self.expect_caught("lint-frontmatter.py", "S1", "--severity", "error")

    def test_a_recipe_count_past_the_threshold_is_reported(self):
        """R-REC-04."""
        rows = "".join(f"| Extra {i} | `extra-{i}` | | x | x |\n" for i in range(20))
        text = (self.repo / "zen/SKILL.md").read_text()
        row = next(line for line in text.split("## Recipes", 1)[1].splitlines(True) if re.match(r"\|[^|]+\| `", line))
        self.edit("zen/SKILL.md", row, row + rows)
        self.expect_reported("validate-recipes.py", "R-REC-04", "--severity", "warning")

    def test_a_rule_stated_in_both_instruction_files_is_reported(self):
        """I3."""
        rule = "- Every rule of this length that appears in both instruction files drifts apart.\n"
        for name in ("AGENTS.md", "CLAUDE.md"):
            path = self.repo / name
            before = path.read_text() if path.exists() else None
            self.addCleanup(path.write_text if before is not None else lambda _, p=path: p.unlink(), before)
            path.write_text((before or "") + "\n" + rule)
        self.expect_reported("lint-instructions.py", "I3")

    def test_a_lesson_past_its_age_limit_is_reported(self):
        """LS-7."""
        self.append("_common/LESSONS.md",
                    "\n| L901 | A fixture failure happened once. | `F3` | A check blocks it. | `Makefile` | 2020-01-01 |\n")
        self.expect_reported("lint-lessons.py", "LS-7")

    def test_a_step_that_verifies_its_own_output_is_reported(self):
        """RO-3."""
        matrix = "nexus/reference/routing-matrix.md"
        self.edit(matrix, "Radar[verify+regression]", "Builder[verify+regression]")
        self.expect_reported("routing-oracle.py", "same-agent verify — `Builder`")

    def test_a_dropped_fallback_field_fails(self):
        """RO-4."""
        self.edit("nexus/reference/output-formats.md", "architect-invoked", "other-invoked")
        self.expect_caught("routing-oracle.py", "RO-4", "--severity", "error")

    def test_a_skill_with_no_routing_surface_fails(self):
        """RO-5."""
        for name in ("routing-matrix", "signal-keywords"):
            path = self._remember(f"nexus/reference/{name}.md")
            path.write_text(re.sub(r"\bcrypt\b", "cipher", path.read_text(), flags=re.I))
        self.expect_caught("routing-oracle.py", "RO-5", "--severity", "error")

    def test_a_retired_nexus_reference_fails(self):
        """RO-7."""
        self.write_new(f"nexus/reference/{sorted(oracle.RETIRED_NEXUS_REFERENCES)[0]}", "# retired\n")
        self.expect_caught("routing-oracle.py", "RO-7", "--severity", "error")

    def test_a_restored_confidence_weight_fails(self):
        """RO-8."""
        self.append("nexus/reference/confidence-scoring.md", "\n| Source | Weight |\n")
        self.expect_caught("routing-oracle.py", "RO-8", "--severity", "error")


RULE_ID = re.compile(r"^\s{2}((?:[A-Z]+-)*(?:REC-)?[A-Z]{0,3}-?\d{1,2})(?::| {1,2}\S)", re.M)


class TestEveryRuleHasAFailingCase(unittest.TestCase):
    def documented(self) -> dict[str, str]:
        makefile = (HERE.parents[1] / "Makefile").read_text()
        scripts = {name for name in re.findall(r"\$\$SCRIPTS/([\w-]+\.py)", makefile)} | {"lint-commits.py"}
        rules = {}
        for name in scripts:
            head = (HERE / name).read_text().split('"""', 2)[1]
            rules.update({rule: name for rule in RULE_ID.findall(head)})
        return rules

    def untested(self, sources: str) -> list[str]:
        return sorted(f"{name} {rule}" for rule, name in self.documented().items()
                      if not re.search(rf"(?<![\w-]){re.escape(rule)}(?![\w-])", sources))

    def test_every_documented_rule_is_named_by_a_test(self):
        tests = "\n".join(path.read_text() for path in HERE.glob("test_*.py"))
        self.assertGreater(len(self.documented()), 50)
        self.assertEqual(self.untested(tests), [])

    def test_a_rule_without_a_test_is_reported(self):
        self.assertIn("lint-lessons.py LS-7", self.untested("LS-1 LS-2 LS-77"))


if __name__ == "__main__":
    unittest.main()
