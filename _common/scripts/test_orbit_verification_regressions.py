#!/usr/bin/env python3
"""Require current executable evidence for DONE and retain verifier diagnostics."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

from test_skill_templates import fixture_environment, template


class OrbitVerificationRegressions(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = tempfile.TemporaryDirectory(prefix="orbit-verification-")
        self.addCleanup(self.workspace.cleanup)
        self.cwd = Path(self.workspace.name)
        self.loop = self.cwd / "loop with spaces"
        self.loop.mkdir()
        (self.loop / "goal.md").write_text("# Goal\nOutput must equal ready.\n")
        (self.loop / "progress.md").write_text("# Progress\n")
        self.runner = self.loop / "run-loop.sh"
        self.runner.write_text(template("run-loop.sh"))

    def verifier(self, body: str = 'test "$(cat output.txt)" = ready\n') -> None:
        (self.loop / "verify.sh").write_text("#!/bin/bash\nset -euo pipefail\n" + body)

    def git(self, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=self.cwd, env=fixture_environment(),
                                capture_output=True, text=True, check=True)
        return result.stdout.strip()

    def prepare_git_fixture(self, hook_body: str = "") -> None:
        self.loop = self.loop.rename(self.cwd / ".loop")
        self.runner = self.loop / "run-loop.sh"
        (self.cwd / ".gitignore").write_text(".loop/\n")
        (self.cwd / "output.txt").write_text("baseline\n")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Verification Fixture")
        self.git("config", "user.email", "verification@example.invalid")
        self.git("add", ".gitignore", "output.txt")
        self.git("commit", "-qm", "fixture baseline")
        if hook_body:
            hook = self.cwd / ".git/hooks/pre-commit"
            hook.write_text("#!/bin/bash\nset -euo pipefail\n" + hook_body)
            hook.chmod(0o755)

    def run_loop(self, body: str = 'printf "ready\\n" > output.txt\ntouch "$LOOP_DIR/done.md"\n',
                 **overrides: str) -> subprocess.CompletedProcess[str]:
        executor = self.loop / "executor.sh"
        executor.write_text("#!/bin/bash\nset -euo pipefail\n" + body)
        environment = {
            **fixture_environment(), "LOOP_DIR": str(self.loop),
            "EXEC_CMD": "bash " + shlex.quote(str(executor)),
            "AUTOCOMMIT": "false", "BRANCH_ISOLATION": "false",
            "MAX_ITERATIONS": "1", "RETRY_LIMIT": "1",
            "SQUASH_ON_DONE": "false", "SQUASH_MSG_ENGINE": "none",
            "ALLOW_UNBOUNDED_RUN": "true", **overrides,
        }
        result = subprocess.run(["bash", str(self.runner)], cwd=self.cwd,
                                env=environment, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def state(self) -> dict[str, str]:
        return dict(line.split("=", 1)
                    for line in (self.loop / "state.env").read_text().splitlines())

    def evidence(self) -> list[tuple[Path, dict]]:
        return [(path.parent, json.loads(path.read_text()))
                for path in sorted((self.loop / "verification").glob("*/result.json"))]

    def assert_not_done(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertNotIn("NEXUS_LOOP_STATUS: DONE", result.stdout)
        self.assertNotEqual(self.state()["LAST_STATUS"], "DONE")

    def test_missing_verifier_never_completes_from_done_marker(self) -> None:
        result = self.run_loop()
        self.assert_not_done(result)
        self.assertEqual(self.state()["LAST_STATUS"], "CONTINUE")
        [(directory, record)] = self.evidence()
        self.assertEqual(record["result"], "SKIP")
        self.assertIsNone(record["exit_code"])
        self.assertIn("UNVERIFIED", (directory / "stderr.log").read_text())

    def test_current_pass_and_done_marker_complete(self) -> None:
        self.verifier()
        result = self.run_loop()
        self.assertIn("NEXUS_LOOP_STATUS: DONE", result.stdout)
        self.assertEqual(self.state()["LAST_STATUS"], "DONE")
        [(_, record)] = self.evidence()
        self.assertEqual((record["result"], record["exit_code"]), ("PASS", 0))
        self.assertIsNone(record["head"])
        self.assertIsNone(record["worktree_dirty"])

    def test_current_pass_without_done_marker_continues(self) -> None:
        self.verifier()
        result = self.run_loop('printf "ready\\n" > output.txt\n')
        self.assert_not_done(result)
        self.assertEqual(self.evidence()[0][1]["result"], "PASS")

    def test_failed_verifier_preserves_both_streams_and_exit(self) -> None:
        self.verifier('printf "observed wrong output\\n"\nprintf "expected ready\\n" >&2\nexit 7\n')
        result = self.run_loop()
        self.assert_not_done(result)
        [(directory, record)] = self.evidence()
        self.assertEqual((record["result"], record["exit_code"]), ("FAIL", 7))
        self.assertEqual((directory / "stdout.log").read_text(), "observed wrong output\n")
        self.assertEqual((directory / "stderr.log").read_text(), "expected ready\n")
        self.assertIn("expected ready", result.stdout)
        self.assertIn(str(directory), result.stdout)

    def test_saved_done_with_no_verifier_is_rejected_at_iteration_cap(self) -> None:
        (self.loop / "state.env").write_text("NEXT_ITERATION=2\nLAST_STATUS=DONE\n")
        (self.loop / "done.md").write_text("Earlier completion claim\n")
        result = self.run_loop('touch "$LOOP_DIR/executor-ran"\n')
        self.assert_not_done(result)
        self.assertEqual(self.state()["LAST_STATUS"], "BLOCKED")
        self.assertFalse((self.loop / "executor-ran").exists())
        [(_, record)] = self.evidence()
        self.assertEqual((record["phase"], record["result"]), ("resume", "SKIP"))

    def test_resume_reruns_verifier_and_rejects_changed_artifact(self) -> None:
        self.verifier()
        self.run_loop()
        previous = {str(path): path.read_bytes()
                    for path in (self.loop / "verification").glob("*/*")}
        (self.cwd / "output.txt").write_text("broken\n")
        result = self.run_loop('touch "$LOOP_DIR/executor-ran"\n')
        self.assert_not_done(result)
        self.assertEqual(self.state()["LAST_STATUS"], "BLOCKED")
        self.assertFalse((self.loop / "executor-ran").exists())
        self.assertEqual(sorted(record["result"] for _, record in self.evidence()), ["FAIL", "PASS"])
        for path, data in previous.items():
            self.assertEqual(Path(path).read_bytes(), data)

    def test_valid_done_resume_rechecks_without_reexecuting_task(self) -> None:
        self.verifier('test "$(cat output.txt)" = ready\nprintf "checked\\n" >> "$LOOP_DIR/checks"\n')
        self.run_loop()
        result = self.run_loop('touch "$LOOP_DIR/executor-ran"\n')
        self.assertIn("NEXUS_LOOP_STATUS: DONE", result.stdout)
        self.assertIn("verify=PASS", result.stdout)
        self.assertFalse((self.loop / "executor-ran").exists())
        self.assertEqual((self.loop / "checks").read_text().splitlines(), ["checked", "checked"])
        self.assertEqual(len(self.evidence()), 2)

    def test_rejected_resume_can_repair_and_verify_in_remaining_iteration(self) -> None:
        self.verifier()
        self.run_loop()
        (self.cwd / "output.txt").write_text("broken\n")
        result = self.run_loop(MAX_ITERATIONS="2")
        self.assertIn("NEXUS_LOOP_STATUS: DONE", result.stdout)
        self.assertEqual(sorted(record["result"] for _, record in self.evidence()),
                         ["FAIL", "PASS", "PASS"])

    def test_failure_preview_is_bounded_without_truncating_saved_output(self) -> None:
        data = "DIAGNOSTIC-START\n" + "x" * 8192 + "\nDIAGNOSTIC-END\n"
        source = self.cwd / "diagnostics.txt"
        source.write_text(data)
        self.verifier('cat diagnostics.txt >&2\nexit 9\n')
        result = self.run_loop()
        self.assert_not_done(result)
        [(directory, record)] = self.evidence()
        self.assertEqual((directory / "stderr.log").read_text(), data)
        self.assertEqual(record["stderr_bytes"], len(data.encode()))
        self.assertNotIn("DIAGNOSTIC-START", result.stdout)
        self.assertIn("DIAGNOSTIC-END", result.stdout)
        self.assertIn("Last 1024 bytes", result.stdout)
        self.assertLess(len(result.stdout), 5000)

    def test_success_output_is_retained_without_repeating_it_in_response(self) -> None:
        data = "FULL-SUCCESS-OUTPUT\n" + "y" * 8192 + "\n"
        (self.cwd / "diagnostics.txt").write_text(data)
        self.verifier('test "$(cat output.txt)" = ready\ncat diagnostics.txt\n')
        result = self.run_loop()
        self.assertIn("NEXUS_LOOP_STATUS: DONE", result.stdout)
        [(directory, record)] = self.evidence()
        self.assertEqual((directory / "stdout.log").read_text(), data)
        self.assertEqual(record["stdout_bytes"], len(data.encode()))
        self.assertNotIn("FULL-SUCCESS-OUTPUT", result.stdout)
        self.assertLess(len(result.stdout), 5000)

    def test_generated_verify_keeps_individual_command_diagnostics(self) -> None:
        checks = ('run_check "acceptance" bash -c '
                  + shlex.quote('printf "domain stdout\\n"; printf "domain stderr\\n" >&2; exit 3'))
        (self.loop / "verify.sh").write_text(template("verify.sh").replace("{{VERIFY_CHECKS}}", checks))
        result = self.run_loop()
        self.assert_not_done(result)
        [(directory, record)] = self.evidence()
        self.assertEqual(record["result"], "FAIL")
        self.assertIn("domain stdout", (directory / "stdout.log").read_text())
        self.assertIn("[FAIL] acceptance", (directory / "stdout.log").read_text())
        self.assertIn("domain stderr", (directory / "stderr.log").read_text())

    def test_unwritable_evidence_destination_cannot_report_done(self) -> None:
        self.verifier()
        (self.loop / "verification").write_text("existing file\n")
        result = self.run_loop()
        self.assert_not_done(result)
        self.assertIn("Cannot create verification evidence directory", result.stdout)

    def test_commit_hook_change_is_verified_before_done(self) -> None:
        self.prepare_git_fixture('printf "broken\\n" > output.txt\ngit add -- output.txt\n')
        self.verifier()
        result = self.run_loop(AUTOCOMMIT="true")
        self.assertEqual(self.git("show", "HEAD:output.txt"), "broken")
        self.assert_not_done(result)
        [(_, record)] = self.evidence()
        self.assertEqual((record["result"], record["head"]), ("FAIL", self.git("rev-parse", "HEAD")))

    def test_unstaged_commit_hook_change_is_not_hidden_by_head(self) -> None:
        self.prepare_git_fixture('printf "broken\\n" > output.txt\n')
        self.verifier()
        result = self.run_loop(AUTOCOMMIT="true")
        self.assertEqual((self.cwd / "output.txt").read_text(), "broken\n")
        self.assert_not_done(result)
        [(_, record)] = self.evidence()
        self.assertEqual(record["result"], "FAIL")
        self.assertTrue(record["worktree_dirty"])

    def test_summary_commit_hook_change_invalidates_saved_done(self) -> None:
        self.prepare_git_fixture(
            'case "$(git branch --show-current)" in\n'
            '  loop/summary-*) printf "broken\\n" > output.txt; git add -- output.txt;;\n'
            'esac\n')
        self.verifier()
        result = self.run_loop(AUTOCOMMIT="true", BRANCH_ISOLATION="true", SQUASH_ON_DONE="true")
        self.assertEqual(self.git("show", "HEAD:output.txt"), "broken")
        self.assert_not_done(result)
        self.assertEqual(self.state()["LAST_STATUS"], "BLOCKED")
        records = [record for _, record in self.evidence() if record["phase"] == "final"]
        self.assertEqual(len(records), 1)
        self.assertEqual((records[0]["result"], records[0]["head"]),
                         ("FAIL", self.git("rev-parse", "HEAD")))

    def test_final_verification_records_current_commit_and_verifier(self) -> None:
        self.prepare_git_fixture()
        self.verifier()
        result = self.run_loop(AUTOCOMMIT="true", BRANCH_ISOLATION="true", SQUASH_ON_DONE="true")
        self.assertIn("NEXUS_LOOP_STATUS: DONE", result.stdout)
        current_head = self.git("rev-parse", "HEAD")
        current_verifier = hashlib.sha256((self.loop / "verify.sh").read_bytes()).hexdigest()
        records = [record for _, record in self.evidence() if record["phase"] == "final"]
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["head"], current_head)
        self.assertEqual(records[0]["verifier_sha256"], current_verifier)
        self.assertFalse(records[0]["worktree_dirty"])
        self.assertEqual(self.state()["LAST_STATUS"], "DONE")


if __name__ == "__main__":
    unittest.main()
