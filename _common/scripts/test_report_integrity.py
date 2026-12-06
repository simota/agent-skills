#!/usr/bin/env python3
"""Development probes for the public client-report contract.

All inputs, a read-only gh stand-in, and filesystem fault injection are local
fixtures. No browser or live GitHub result is implied. Set the test-only
REPORT_INTEGRITY_PACKAGE_ROOT to replay these probes against a frozen package.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
PACKAGE_ROOT = Path(os.environ.get("REPORT_INTEGRITY_PACKAGE_ROOT", str(ROOT)))
SCRIPT = PACKAGE_ROOT / "launch/scripts/generate-report.js"
NODE = shutil.which("node")
AS_OF = "2026-12-06T12:00:00Z"
PREVIOUS = b"previous complete report\n"


class VisibleHTML(HTMLParser):
    """Inspect delivered markup without executing scripts or fetching URLs."""

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.text = []
        self.hidden = 0
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag in ("script", "style"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.text.append(data)


@unittest.skipUnless(NODE, "Node.js is required")
class ReportIntegrityTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="report-integrity-")
        self.addCleanup(temporary.cleanup)
        self.work = Path(temporary.name)
        self.bin = self.work / "bin"
        self.bin.mkdir()
        self.input = self.work / "prs.json"
        self.output = self.work / "report.html"
        self.calls = self.work / "gh-calls.jsonl"
        self.calls.touch()
        self.clock = self.work / "clock.cjs"
        self.clock.write_text(
            "const RealDate = Date; global.Date = class extends RealDate {"
            "constructor(...args) {super(...(args.length ? args : ["
            + json.dumps(AS_OF)
            + "]));} static now() {return new RealDate("
            + json.dumps(AS_OF) + ").getTime();}};\n"
        )
        gh = self.bin / "gh"
        gh.write_text(f"#!{sys.executable}\n" + '''import json, os, sys
from pathlib import Path
with open(os.environ['REPORT_TEST_GH_CALLS'], 'a') as log:
    log.write(json.dumps(sys.argv[1:]) + '\\n')
if sys.argv[1:3] == ['pr', 'list']:
    if os.environ.get('REPORT_TEST_GH_PR_FAIL'):
        sys.exit(1)
    print(Path(os.environ['REPORT_TEST_INPUT']).read_text())
else:
    if os.environ.get('REPORT_TEST_GH_REPO_FAIL'):
        sys.exit(1)
    print('owner/repo')
''')
        gh.chmod(0o755)
        self.env = {key: value for key, value in os.environ.items()
                    if key not in ("NODE_OPTIONS", "NODE_PATH")}
        self.env.update(
            PATH=str(self.bin) + os.pathsep + self.env["PATH"],
            NODE_OPTIONS=f"--require={self.clock}",
            REPORT_TEST_GH_CALLS=str(self.calls),
            REPORT_TEST_INPUT=str(self.input),
        )
        self.write_records([self.pr()])

    def pr(self, **overrides):
        return dict({
            "number": 7, "title": "fix(api): repair retry handling",
            "author": {"login": "alice"}, "additions": 100,
            "deletions": 0, "changedFiles": 2, "labels": [],
            "createdAt": "2026-01-01T00:00:00Z",
            "mergedAt": "2026-12-05T01:00:00Z",
            "url": "https://github.com/owner/repo/pull/7",
        }, **overrides)

    def write_records(self, records):
        self.input.write_text(json.dumps(records, ensure_ascii=False))

    def run_report(self, *args):
        return subprocess.run(
            [NODE, str(SCRIPT), *map(str, args)], cwd=self.work,
            env=self.env, text=True, capture_output=True, timeout=20,
        )

    def offline(self, *args):
        return self.run_report("--input", self.input, "--repo", "owner/repo",
                               "--as-of", AS_OF, *args)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_rejected_without_damage(self, result):
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.output.read_bytes(), PREVIOUS)
        self.assertNotIn("Report generated:", result.stdout)

    def json_data(self, result):
        self.assert_success(result)
        return json.loads(result.stdout)

    def test_live_gh_collection_remains_supported(self):
        data = self.json_data(self.run_report("--repo", "owner/repo", "--json"))
        self.assertEqual(data["summary"]["totalTasks"], 1)
        self.assertEqual(float(data["summary"]["totalHours"]), 1.5)
        calls = [json.loads(line) for line in self.calls.read_text().splitlines()]
        self.assertTrue(any(call[:2] == ["pr", "list"] for call in calls))
        self.assertFalse(any(call[:2] == ["repo", "view"] for call in calls))

    def test_saved_export_never_calls_gh(self):
        self.env.update(REPORT_TEST_GH_PR_FAIL="1", REPORT_TEST_GH_REPO_FAIL="1")
        data = self.json_data(self.offline("--json"))
        self.assertEqual(data["summary"]["totalTasks"], 1)
        self.assertEqual(self.calls.read_text(), "")

    def test_scope_counts_and_cutoff_do_not_impersonate_acquisition_time(self):
        self.write_records([self.pr(number=1), self.pr(number=2, mergedAt="2026-11-01T00:00:00Z")])
        cutoff = "2026-12-05T23:00:00Z"
        data = self.json_data(self.run_report(
            "--input", self.input, "--repo", "owner/repo", "--as-of", cutoff, "--json"))
        meta = data["meta"]
        self.assertEqual(meta["source"], "file")
        self.assertEqual(meta["sourceRecords"], 2)
        self.assertEqual(meta["selectedRecords"], 1)
        self.assertEqual(datetime.fromisoformat(meta["reportingCutoff"].replace("Z", "+00:00")),
                         datetime.fromisoformat(cutoff.replace("Z", "+00:00")))
        self.assertEqual(datetime.fromisoformat(meta["generatedAt"].replace("Z", "+00:00")),
                         datetime.fromisoformat(AS_OF.replace("Z", "+00:00")))

    def test_assumed_ranges_match_the_preserved_point_estimate(self):
        self.write_records([self.pr(number=1),
                            self.pr(number=2, additions=0, deletions=0, changedFiles=0)])
        data = self.json_data(self.offline("--json"))
        for record in data["prs"]:
            self.assertAlmostEqual(record["hoursRange"]["min"], round(record["hours"] * 0.7, 2))
            self.assertAlmostEqual(record["hoursRange"]["max"], round(record["hours"] * 1.5, 2))
        self.assertEqual(float(data["summary"]["totalHours"]), 2)
        self.assertAlmostEqual(data["summary"]["totalHoursRange"]["min"], 1.4)
        self.assertAlmostEqual(data["summary"]["totalHoursRange"]["max"], 3)
        self.assert_success(self.offline("--output", self.output))
        text = " ".join(VisibleHTML(self.output.read_text()).text)
        self.assertIn("仮定", text)
        self.assertIn("基準", text)

    def test_empty_export_produces_valid_zero_report(self):
        self.write_records([])
        data = self.json_data(self.offline("--days", "7", "--json"))
        self.assertEqual(data["summary"]["totalTasks"], 0)
        self.assertEqual(float(data["summary"]["totalHours"]), 0)
        self.assertEqual(data["charts"]["daily"]["data"], [0] * 7)
        self.assert_success(self.offline("--output", self.output))
        self.assertTrue(self.output.is_file())
        self.assertNotIn("NaN", self.output.read_text())

    def test_longest_supported_calendar_window(self):
        data = self.json_data(self.offline("--days", "36600", "--json"))
        self.assertEqual(len(data["charts"]["daily"]["data"]), 36600)
        self.assertEqual(len(data["charts"]["daily"]["labels"]), 36600)
        self.assertEqual(sum(data["charts"]["daily"]["data"]), 1.5)

    def test_period_and_author_filters_apply_to_saved_records(self):
        self.write_records([
            self.pr(number=1, mergedAt="2026-11-30T00:00:00Z"),
            self.pr(number=2, mergedAt="2026-12-06T12:00:00Z"),
            self.pr(number=3, mergedAt="2026-11-29T23:59:59Z"),
            self.pr(number=4, mergedAt="2026-12-07T00:00:00Z"),
            self.pr(number=5, author={"login": "bob"}),
        ])
        self.env["TZ"] = "America/Los_Angeles"
        data = self.json_data(self.offline("--days", "7", "--author", "alice", "--json"))
        self.assertEqual([pr["number"] for pr in data["prs"]], [1, 2])
        self.assertEqual(data["meta"]["startDate"], "2026-11-30")
        self.assertEqual(data["meta"]["endDate"], "2026-12-06")
        self.assertEqual(data["charts"]["daily"]["labels"][0], "11/30")
        self.assertEqual(data["charts"]["daily"]["labels"][-1], "12/6")

    def test_as_of_excludes_later_merges_on_the_same_day(self):
        self.write_records([
            self.pr(number=1, mergedAt="2026-12-06T11:59:59Z"),
            self.pr(number=2, mergedAt="2026-12-06T12:00:01Z"),
        ])
        data = self.json_data(self.offline("--json"))
        self.assertEqual([pr["number"] for pr in data["prs"]], [1])

    def test_missing_or_invalid_statistics_fail_before_publication(self):
        for field in ("additions", "deletions", "changedFiles"):
            for value in (None, -1, 1.5, "100", True, 9007199254740992):
                with self.subTest(field=field, value=value):
                    self.write_records([self.pr(**{field: value})])
                    self.output.write_bytes(PREVIOUS)
                    result = self.run_report("--repo", "owner/repo", "--output", self.output)
                    self.assert_rejected_without_damage(result)
            with self.subTest(field=field, value="missing"):
                record = self.pr()
                del record[field]
                self.write_records([record])
                self.output.write_bytes(PREVIOUS)
                self.assert_rejected_without_damage(
                    self.run_report("--repo", "owner/repo", "--output", self.output))

    def test_null_author_and_zero_statistics_are_valid(self):
        self.write_records([self.pr(author=None, additions=0, deletions=0, changedFiles=0)])
        data = self.json_data(self.offline("--json"))
        self.assertEqual(data["summary"]["totalTasks"], 1)
        self.assertEqual(float(data["summary"]["totalHours"]), 0.5)
        self.assertEqual(data["prs"][0]["author"], "unknown")

    def test_corrupt_out_of_window_records_cannot_hide_from_validation(self):
        self.write_records([
            self.pr(number=1),
            self.pr(number=2, mergedAt="2025-06-01T00:00:00Z", additions=None),
        ])
        self.output.write_bytes(PREVIOUS)
        self.assert_rejected_without_damage(
            self.run_report("--repo", "owner/repo", "--output", self.output))

    def test_duplicate_pr_number_is_rejected(self):
        self.write_records([self.pr(), self.pr(title="second record for same PR")])
        self.output.write_bytes(PREVIOUS)
        self.assert_rejected_without_damage(
            self.run_report("--repo", "owner/repo", "--output", self.output))

    def test_malformed_record_shapes_and_dates_are_rejected(self):
        changes = (
            {"number": 0}, {"number": 1.5}, {"number": True},
            {"title": None}, {"author": {"login": False}}, {"author": "alice"},
            {"labels": None}, {"labels": [{"name": False}]}, {"url": None},
            {"createdAt": "not-a-date"}, {"mergedAt": "2026-13-01T00:00:00Z"},
            {"mergedAt": "2026-02-30T00:00:00Z"}, {"mergedAt": "2026-12-05"},
        )
        for change in changes:
            with self.subTest(change=change):
                self.write_records([self.pr(**change)])
                self.output.write_bytes(PREVIOUS)
                self.assert_rejected_without_damage(
                    self.run_report("--repo", "owner/repo", "--output", self.output))

    def test_safe_integer_overflow_is_rejected(self):
        for records in (
            [self.pr(additions=9007199254740991, deletions=1)],
            [self.pr(number=1, additions=9007199254740991),
             self.pr(number=2, additions=9007199254740991)],
        ):
            with self.subTest(records=records):
                self.write_records(records)
                self.output.write_bytes(PREVIOUS)
                self.assert_rejected_without_damage(
                    self.run_report("--repo", "owner/repo", "--output", self.output))

    def test_safe_integer_fields_cannot_exceed_hour_precision(self):
        # All three fields individually satisfy the integer input contract;
        # converting the resulting range to two decimals would lose precision.
        self.write_records([self.pr(additions=50, deletions=0,
                                    changedFiles=9007199254740991)])
        self.output.write_bytes(PREVIOUS)
        result = self.run_report("--repo", "owner/repo", "--output", self.output)
        self.assert_rejected_without_damage(result)
        self.assertIn("precision", result.stderr.lower())

    def test_half_hour_rounding_and_safe_cent_boundary_remain_exact(self):
        for lines, expected in ((74, "0.5"), (75, "1.0"), (76, "1.0"),
                                (124, "1.0"), (125, "1.5"), (126, "1.5")):
            with self.subTest(lines=lines):
                self.write_records([self.pr(additions=lines, deletions=0, changedFiles=0)])
                data = self.json_data(self.run_report("--repo", "owner/repo", "--json"))
                self.assertEqual(Decimal(data["summary"]["totalHours"]), Decimal(expected))

        # A half-hour's upper range is 75 cents. The largest such range whose
        # cent count is an exactly representable JS integer is still valid.
        half_hours = 9007199254740991 // 75
        self.write_records([self.pr(additions=50, deletions=0,
                                    changedFiles=2 * (half_hours - 1))])
        result = self.run_report("--repo", "owner/repo", "--json")
        self.assert_success(result)
        data = json.loads(result.stdout, parse_float=Decimal)
        self.assertEqual(Decimal(data["summary"]["totalHours"]), Decimal(half_hours) / 2)
        self.assertEqual(data["summary"]["totalHoursRange"]["min"],
                         Decimal(half_hours * 35) / 100)
        self.assertEqual(data["summary"]["totalHoursRange"]["max"],
                         Decimal(half_hours * 75) / 100)

    def test_invalid_saved_json_and_option_values_preserve_previous_output(self):
        self.input.write_text('{"broken":')
        self.output.write_bytes(PREVIOUS)
        self.assert_rejected_without_damage(self.offline("--output", self.output))
        self.write_records([self.pr()])
        for instant in ("not-a-date", "2026-02-30T00:00:00Z", "2026-12-06"):
            with self.subTest(instant=instant):
                self.assert_rejected_without_damage(self.run_report(
                    "--input", self.input, "--repo", "owner/repo", "--as-of", instant,
                    "--output", self.output))
        self.assertEqual(self.calls.read_text(), "")

    def test_repo_identification_failure_is_not_a_completed_report(self):
        self.env["REPORT_TEST_GH_REPO_FAIL"] = "1"
        self.output.write_bytes(PREVIOUS)
        self.assert_rejected_without_damage(self.run_report("--output", self.output))

    def test_unknown_template_placeholder_fails_without_replacing_output(self):
        template = self.work / "custom.html"
        template.write_text("<h1>{{PROJECT_NAME}}</h1><p>{{UNDEFINED_FIELD}}</p>")
        self.output.write_bytes(PREVIOUS)
        self.assert_rejected_without_damage(self.run_report(
            "--repo", "owner/repo", "--template", template, "--output", self.output))

    def test_unknown_digit_and_lowercase_template_names_are_rejected(self):
        template = self.work / "custom.html"
        for placeholder in ("{{UNDEFINED_FIELD_2}}", "{{undefined_field}}"):
            with self.subTest(placeholder=placeholder):
                template.write_text("<h1>{{PROJECT_NAME}}</h1><p>" + placeholder + "</p>")
                self.output.write_bytes(PREVIOUS)
                self.assert_rejected_without_damage(self.run_report(
                    "--repo", "owner/repo", "--template", template, "--output", self.output))

    def test_known_template_keeps_digit_and_lowercase_braces_in_user_text(self):
        title = "fix: retain {{UNDEFINED_FIELD_2}} and {{undefined_field}} as supplied text"
        self.write_records([self.pr(title=title)])
        template = self.work / "custom.html"
        template.write_text("<h1>{{PROJECT_NAME}}</h1><table>{{TABLE_ROWS}}</table>")
        self.assert_success(self.run_report(
            "--repo", "owner/repo", "--template", template, "--output", self.output))
        visible = "".join(VisibleHTML(self.output.read_text()).text)
        self.assertIn("owner/repo", visible)
        self.assertIn(title, visible)

    def test_placeholder_looking_user_text_is_preserved_and_escaped_once(self):
        title = "fix: <img src=x onerror=alert(1)> & {{UNDEFINED_FIELD}} 'quote'"
        self.write_records([self.pr(title=title)])
        result = self.run_report("--repo", "owner/repo", "--output", self.output)
        self.assert_success(result)
        html = self.output.read_text()
        self.assertIn("&lt;img src=x onerror=alert(1)&gt; &amp; {{UNDEFINED_FIELD}}", html)
        self.assertNotIn("&amp;lt;img", html)
        parsed = VisibleHTML(html)
        self.assertFalse(any(tag == "img" and attrs.get("src") == "x"
                             for tag, attrs in parsed.tags))
        self.assertIn(title, "".join(parsed.text))

    def test_template_output_aliases_are_rejected_without_destroying_template(self):
        template = self.work / "custom.html"
        original = b"<p>{{PROJECT_NAME}}</p>\n"
        for hardlink in (False, True):
            with self.subTest(hardlink=hardlink):
                template.write_bytes(original)
                output = template
                if hardlink:
                    output = self.work / "alias.html"
                    os.link(template, output)
                result = self.run_report("--repo", "owner/repo", "--template", template,
                                         "--output", output)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(template.read_bytes(), original)
                self.assertEqual(output.read_bytes(), original)

    def test_saved_input_output_aliases_are_rejected_without_destroying_input(self):
        original = self.input.read_bytes()
        for hardlink in (False, True):
            with self.subTest(hardlink=hardlink):
                output = self.input
                if hardlink:
                    output = self.work / "input-alias.html"
                    os.link(self.input, output)
                result = self.offline("--output", output)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(self.input.read_bytes(), original)
                self.assertEqual(output.read_bytes(), original)

    def test_output_symlinks_are_rejected_and_their_targets_preserved(self):
        destination = self.work / "foreign.html"
        for dangling in (False, True):
            with self.subTest(dangling=dangling):
                self.output.unlink(missing_ok=True)
                destination.unlink(missing_ok=True)
                if not dangling:
                    destination.write_bytes(PREVIOUS)
                self.output.symlink_to(destination)
                result = self.run_report("--repo", "owner/repo", "--output", self.output)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue(self.output.is_symlink())
                if dangling:
                    self.assertFalse(destination.exists())
                else:
                    self.assertEqual(destination.read_bytes(), PREVIOUS)

    def test_replacing_a_private_report_preserves_its_permissions(self):
        self.output.write_bytes(PREVIOUS)
        self.output.chmod(0o600)
        self.assert_success(self.run_report("--repo", "owner/repo", "--output", self.output))
        self.assertNotEqual(self.output.read_bytes(), PREVIOUS)
        self.assertEqual(self.output.stat().st_mode & 0o7777, 0o600,
                         "publication widened access to a private existing report")

    def test_new_output_is_created_without_a_previous_report(self):
        self.assertFalse(self.output.exists())
        self.assert_success(self.run_report("--repo", "owner/repo", "--output", self.output))
        self.assertTrue(self.output.is_file())
        self.assertFalse(self.output.is_symlink())
        self.assertIn("fix(api): repair retry handling",
                      "".join(VisibleHTML(self.output.read_text()).text))

    def fault_preload(self, operation):
        preload = self.work / "fault.cjs"
        preload.write_text('''const fs = require('fs');
const originalWrite = fs.writeFileSync;
if (process.env.REPORT_TEST_FAULT === 'write') {
  fs.writeFileSync = function(file, data, options) {
    originalWrite.call(fs, file, 'partial', options);
    const error = new Error('fixture ENOSPC after partial write');
    error.code = 'ENOSPC'; throw error;
  };
} else if (process.env.REPORT_TEST_FAULT === 'rename') {
  fs.renameSync = function() {
    const error = new Error('fixture EACCES before publication');
    error.code = 'EACCES'; throw error;
  };
}
''')
        self.env.update(REPORT_TEST_FAULT=operation,
                        NODE_OPTIONS=f"--require={self.clock} --require={preload}")

    def assert_fault_preserves_and_cleans(self, operation):
        self.output.write_bytes(PREVIOUS)
        self.fault_preload(operation)
        before = {path.relative_to(self.work) for path in self.work.rglob("*")}
        result = self.run_report("--repo", "owner/repo", "--output", self.output)
        self.assert_rejected_without_damage(result)
        after = {path.relative_to(self.work) for path in self.work.rglob("*")}
        self.assertEqual(after, before, "failed publication left temporary artifacts")
        self.env.pop("REPORT_TEST_FAULT")
        self.env["NODE_OPTIONS"] = f"--require={self.clock}"
        self.assert_success(self.run_report("--repo", "owner/repo", "--output", self.output))
        self.assertNotEqual(self.output.read_bytes(), PREVIOUS)

    def test_partial_write_failure_preserves_previous_report_and_allows_retry(self):
        self.assert_fault_preserves_and_cleans("write")

    def test_rename_failure_preserves_previous_report_and_allows_retry(self):
        self.assert_fault_preserves_and_cleans("rename")

    def cleanup_fault_preload(self, *, rename_fails=False):
        preload = self.work / "cleanup-fault.cjs"
        preload.write_text('''const fs = require('fs');
const rename = fs.renameSync;
const remove = fs.rmSync;
let published = false;
fs.renameSync = function(...args) {
  if (process.env.REPORT_TEST_RENAME_FAIL === '1') {
    const error = new Error('fixture rename denied before publication');
    error.code = 'EACCES'; throw error;
  }
  const result = rename.apply(fs, args);
  published = true;
  return result;
};
fs.rmSync = function(...args) {
  if (published || process.env.REPORT_TEST_RENAME_FAIL === '1') {
    const error = new Error('fixture cleanup denied');
    error.code = 'EACCES'; throw error;
  }
  return remove.apply(fs, args);
};
''')
        self.env.update(REPORT_TEST_RENAME_FAIL="1" if rename_fails else "0",
                        NODE_OPTIONS=f"--require={self.clock} --require={preload}")

    def test_cleanup_failure_after_rename_reports_published_success(self):
        self.output.write_bytes(PREVIOUS)
        self.cleanup_fault_preload()
        result = self.run_report("--repo", "owner/repo", "--output", self.output)
        self.assert_success(result)
        self.assertNotEqual(self.output.read_bytes(), PREVIOUS)
        self.assertIn("fix(api): repair retry handling",
                      "".join(VisibleHTML(self.output.read_text()).text))
        self.assertIn("Report generated:", result.stdout)
        self.assertIn("Warning:", result.stderr)
        self.assertIn("published", result.stderr)
        self.assertIn("fixture cleanup denied", result.stderr)
        self.assertNotIn("Error:", result.stderr)

    def test_cleanup_failure_before_publication_keeps_original_failure(self):
        self.output.write_bytes(PREVIOUS)
        self.cleanup_fault_preload(rename_fails=True)
        result = self.run_report("--repo", "owner/repo", "--output", self.output)
        self.assert_rejected_without_damage(result)
        self.assertIn("fixture rename denied before publication", result.stderr)
        self.assertIn("Warning:", result.stderr)
        self.assertIn("fixture cleanup denied", result.stderr)
        self.assertNotIn("report published", result.stderr)

    def test_default_html_has_no_external_render_dependency(self):
        self.assert_success(self.offline("--output", self.output))
        parsed = VisibleHTML(self.output.read_text())
        for tag, attrs in parsed.tags:
            if tag in ("script", "img", "link", "iframe", "object"):
                for attr in ("src", "href", "data"):
                    self.assertFalse(re.match(r"^(?:https?:)?//", attrs.get(attr, "")),
                                     f"external render dependency: {tag} {attrs}")
        self.assertNotRegex(self.output.read_text(), r"\bnew\s+Chart\s*\(")
        self.assertIn("fix(api): repair retry handling", "".join(parsed.text))

    def test_merged_prs_are_not_claimed_as_project_completion(self):
        data = self.json_data(self.offline("--json"))
        self.assertNotIn(data["summary"].get("completionRate"), ("0%", "100%"))
        self.assert_success(self.offline("--output", self.output))
        text = " ".join(VisibleHTML(self.output.read_text()).text)
        self.assertNotRegex(text, r"100%\s*完了率")
        self.assertNotIn("完了タスク", text)

    def test_generated_numeric_calendar_and_title_properties(self):
        rng = random.Random(20261206)
        as_of = datetime(2026, 12, 6, 12, tzinfo=timezone.utc)
        prefixes = ("feat", "fix", "refactor", "docs", "test", "chore", "perf", "style")
        records = []
        for index in range(120):
            merged = as_of - timedelta(days=rng.randrange(45), seconds=rng.randrange(43200))
            records.append(self.pr(
                number=index + 1,
                title=f"{rng.choice(prefixes)}(scope)!: case {index} <>&'\" {{literal}} 日本語",
                additions=rng.randrange(10000), deletions=rng.randrange(10000),
                changedFiles=rng.randrange(70),
                author={"login": rng.choice(("alice", "bob"))},
                mergedAt=merged.strftime("%Y-%m-%dT%H:%M:%SZ"),
            ))
        self.write_records(records)
        for days, author in ((1, None), (7, "alice"), (30, "bob"), (60, None)):
            with self.subTest(days=days, author=author):
                args = ["--days", str(days), "--json"]
                if author:
                    args += ["--author", author]
                data = self.json_data(self.offline(*args))
                cutoff = (as_of - timedelta(days=days - 1)).date()
                expected = [record for record in records
                            if datetime.fromisoformat(record["mergedAt"].replace("Z", "+00:00")).date() >= cutoff
                            and (author is None or record["author"]["login"] == author)]
                def hours(record):
                    amount = max(0.5, (record["additions"] + record["deletions"]) / 100
                                 + record["changedFiles"] * 0.25)
                    return math.floor(amount * 2 + 0.5) / 2
                self.assertEqual([record["number"] for record in data["prs"]],
                                 [record["number"] for record in expected])
                self.assertEqual(float(data["summary"]["totalHours"]), sum(map(hours, expected)))
                self.assertEqual(sum(data["charts"]["daily"]["data"]), sum(map(hours, expected)))
                self.assertEqual(len(data["charts"]["daily"]["data"]), days)
                expected_dates = [(cutoff + timedelta(days=offset)) for offset in range(days)]
                self.assertEqual(data["charts"]["daily"]["labels"],
                                 [f"{date.month}/{date.day}" for date in expected_dates])
                self.assertEqual([record["title"] for record in data["prs"]],
                                 [record["title"] for record in expected])
        self.assert_success(self.offline("--days", "60", "--output", self.output))
        parsed = VisibleHTML(self.output.read_text())
        self.assertFalse(any(any(name.startswith("on") for name in attrs)
                             for _, attrs in parsed.tags))
        text = "".join(parsed.text)
        for record in records:
            self.assertIn(record["title"], text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
