#!/usr/bin/env python3
"""Measure 15 preregistered report CLI runs, with a stub gh and fixed Date.

This measures local Node startup, stub invocation, aggregation and HTML file
generation. It is NOT live GitHub, network, model, browser, PDF or isolation
evaluation. All attempts are retained; there is no warm-up or retry selection.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import platform
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time


SEED = 20261206
FIXED_DATE = "2026-12-06T12:00:00.000Z"
TIMEOUT_SECONDS = 20
DATE_PRELOAD = r"""const NativeDate = Date;
const fixedNow = NativeDate.parse('2026-12-06T12:00:00.000Z');
function FixedDate(...args) {
  if (new.target) return Reflect.construct(NativeDate, args.length ? args : [fixedNow], new.target);
  return new NativeDate(fixedNow).toString();
}
Object.setPrototypeOf(FixedDate, NativeDate);
FixedDate.prototype = NativeDate.prototype;
FixedDate.now = () => fixedNow;
global.Date = FixedDate;
"""
GH_STUB_BODY = r"""import json, os, pathlib, sys
with open(os.environ['REPORT_BENCH_GH_LOG'], 'a', encoding='utf-8') as log:
    log.write(json.dumps(sys.argv[1:]) + '\n')
if sys.argv[1:3] != ['pr', 'list']:
    print('Unexpected stub command', file=sys.stderr)
    sys.exit(71)
sys.stdout.write(pathlib.Path(os.environ['REPORT_BENCH_FIXTURE']).read_text(encoding='utf-8'))
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def manifest(root: Path) -> dict:
    result = {}
    for path in sorted(root.rglob("*")):
        relative = str(path.relative_to(root))
        if path.is_symlink():
            result[relative] = {"kind": "symlink", "target": os.readlink(path)}
        elif path.is_file():
            data = path.read_bytes()
            result[relative] = {"kind": "file", "bytes": len(data), "sha256": sha(data)}
    return result


def git_head(root: Path) -> str | None:
    git = shutil.which("git")
    if not git:
        return None
    run = subprocess.run([git, "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return run.stdout.strip() if run.returncode == 0 else None


def fixture(count: int) -> list[dict]:
    return [{"number": i, "title": f"BENCHMARK-TITLE-{i:04d}",
             "author": {"login": "report-author"}, "createdAt": "2026-11-28T08:00:00Z",
             "mergedAt": f"2026-12-{1 + (i - 1) % 6:02d}T06:00:00Z",
             "additions": 100 + i % 17 * 5, "deletions": i % 7 * 3,
             "changedFiles": 1 + i % 9, "labels": [{"name": "enhancement"}],
             "url": f"https://github.com/sample-lab/service/pull/{i}"}
            for i in range(1, count + 1)]


def expected_hours(records: list[dict]) -> str:
    # Integer half-hour arithmetic, independently derived from the public formula.
    units = sum(max(1, (2 * (p["additions"] + p["deletions"])
                       + 50 * p["changedFiles"] + 50) // 100) for p in records)
    return f"{units / 2:.1f}"


class FooterCells(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_footer = False
        self.cell = None
        self.cells = []

    def handle_starttag(self, tag, attrs):
        if tag == "tfoot":
            self.in_footer = True
        if tag == "td" and self.in_footer:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.cells.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        if tag == "tfoot":
            self.in_footer = False


def probe(html: str, records: list[dict]) -> dict:
    parser = FooterCells()
    parser.feed(html)
    observed = None
    for index, cell in enumerate(parser.cells[:-1]):
        if cell != "合計":
            continue
        value = parser.cells[index + 1]
        match = re.search(r"基準\s+([0-9]+\.[0-9]+)\s*h", value)
        if match is None:
            match = re.fullmatch(r"([0-9]+\.[0-9]+)\s*h", value)
        observed = match[1] if match else None
    title_counts = {p["title"]: html.count(p["title"]) for p in records}
    seen_count = len(re.findall(r"BENCHMARK-TITLE-[0-9]{4}", html))
    expected = expected_hours(records)
    titles_ok = all(n == 1 for n in title_counts.values()) and seen_count == len(records)
    return {"expected_title_count": len(records), "observed_title_count": seen_count,
            "each_title_exactly_once": titles_ok,
            "title_count_mismatches": {k: n for k, n in title_counts.items() if n != 1},
            "expected_totalHours": expected, "observed_footer_totalHours": observed,
            "totalHours_matches": observed == expected, "passed": titles_ok and observed == expected}


def probe_self_test() -> dict:
    records = fixture(1)
    title = records[0]["title"]
    hours = expected_hours(records)
    prefix = f"<table><tbody><tr><td>{title}</td></tr></tbody><tfoot><tr><td>合計</td><td>"
    suffix = "</td></tr></tfoot></table>"
    cases = {"point_total": (prefix + hours + "h" + suffix, True),
             "range_and_point_total": (prefix + "1.00–9.00h<br><small>基準 " + hours + "h</small>" + suffix, True),
             "wrong_total": (prefix + "99999.0h" + suffix, False),
             "missing_title": ((prefix + hours + "h" + suffix).replace(title, "missing"), False),
             "duplicate_title": (prefix + hours + "h" + suffix + title, False)}
    outcomes = {name: probe(html, records)["passed"] == expected for name, (html, expected) in cases.items()}
    if not all(outcomes.values()):
        raise ValueError("Benchmark probe self-test failed before measurements")
    return outcomes


def stream_text(value) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value or ""


def summarize(records: list[dict]) -> dict:
    groups = {}
    for task, condition in [("compatible-1", "A"), ("compatible-1", "B"),
                            ("compatible-500", "A"), ("compatible-500", "B"),
                            ("offline-500", "B")]:
        runs = [r for r in records if r["task"] == task and r["condition"] == condition]
        samples = [r["elapsed_seconds"] for r in runs]
        groups[f"{task}/{condition}"] = {"samples_seconds": samples,
            "median_seconds": statistics.median(samples), "min_seconds": min(samples),
            "max_seconds": max(samples), "all_three_completed": len(runs) == 3,
            "all_simple_probes_passed": all(r["simple_quality_passed"] for r in runs)}
    ratios = {}
    for task in ["compatible-1", "compatible-500"]:
        a, b = groups[f"{task}/A"], groups[f"{task}/B"]
        ratio = b["median_seconds"] / a["median_seconds"]
        ratios[task] = {"candidate_over_baseline_median": ratio, "limit": 2.0,
                        "time_gate_passed": ratio <= 2.0}
    offline = groups["offline-500/B"]["samples_seconds"]
    quality = len(records) == 15 and all(r["simple_quality_passed"] for r in records)
    unchanged = all(r["package_unchanged"] and r["copy_matches_registration"] for r in records)
    timing = all(x["time_gate_passed"] for x in ratios.values()) and all(t <= 2.0 for t in offline)
    return {"groups": groups, "compatible_ratios": ratios,
            "offline_each_sample_limit_seconds": 2.0,
            "offline_each_sample_within_limit": [t <= 2.0 for t in offline],
            "all_simple_quality_probes_passed": quality, "all_package_copies_unchanged": unchanged,
            "timing_gates_passed": timing, "measurement_gates_passed": quality and unchanged and timing,
            "interpretation": "Local CLI timing with a gh stub; simple probes are not the full acceptance suite."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True, help="baseline launch skill directory")
    parser.add_argument("--candidate", type=Path, required=True, help="frozen candidate launch skill directory")
    parser.add_argument("--output", type=Path, required=True, help="new result directory; never overwritten")
    args = parser.parse_args()
    sources = {"A": args.baseline.resolve(), "B": args.candidate.resolve()}
    for path in sources.values():
        if not (path / "scripts/generate-report.js").is_file() or not (path / "templates/client-report.html").is_file():
            parser.error(f"Not a report skill package: {path}")
    node = shutil.which("node")
    if not node:
        parser.error("Node.js is required")
    output = args.output.resolve()
    if output.exists():
        parser.error("Output must be a new directory; prior results are never overwritten")
    if any(output.is_relative_to(source) for source in sources.values()):
        parser.error("Output must not be inside either measured package")
    checks = probe_self_test()
    output.mkdir(parents=True)
    (output / "fixtures").mkdir()
    (output / "runs").mkdir()
    inputs = {count: fixture(count) for count in [1, 500]}
    fixture_data = {count: (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode() for count, data in inputs.items()}
    for count, data in fixture_data.items():
        (output / "fixtures" / f"prs-{count}.json").write_bytes(data)
    (output / "fixed-date.cjs").write_text(DATE_PRELOAD)
    stub = f"#!{sys.executable}\n" + GH_STUB_BODY
    (output / "gh-stub.py").write_text(stub)
    schedule = [{"task": task, "count": count, "condition": condition, "repetition": repetition}
                for task, count, conditions in [("compatible-1", 1, ["A", "B"]),
                                                 ("compatible-500", 500, ["A", "B"]),
                                                 ("offline-500", 500, ["B"])]
                for condition in conditions for repetition in range(1, 4)]
    random.Random(SEED).shuffle(schedule)
    frozen = {condition: manifest(path) for condition, path in sources.items()}
    registration = {"schema_version": 1, "registered_at_utc": utc_now(), "seed": SEED,
        "report_cli_launches": 15, "repetitions": 3, "schedule": schedule,
        "source_paths": {k: str(v) for k, v in sources.items()}, "package_manifests": frozen,
        "source_git_head_if_available": {k: git_head(v) for k, v in sources.items()},
        "benchmark_sha256": sha(Path(__file__).read_bytes()),
        "fixtures": {str(n): {"sha256": sha(data), "bytes": len(data), "expected_totalHours": expected_hours(inputs[n])} for n, data in fixture_data.items()},
        "fixed_report_clock": FIXED_DATE, "date_preload_sha256": sha(DATE_PRELOAD.encode()),
        "gh_stub_sha256": sha(stub.encode()), "node_binary": node,
        "node_version": subprocess.check_output([node, "--version"], text=True).strip(),
        "python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count(),
        "timeout_seconds": TIMEOUT_SECONDS, "retries": 0, "warmup_runs": 0,
        "timed_region": "One fresh Node process through exit, including stub gh for compatible tasks; excludes fixture/copy preparation and post-run probes.",
        "time_gate": {"compatible_candidate_over_baseline_median_maximum": 2.0, "offline_each_sample_seconds_maximum": 2.0},
        "quality_gate": "Exit zero, report exists, each fixture title exactly once, footer point estimate matches, expected gh call count, package unchanged.",
        "environment_overrides": {"TZ": "UTC", "NODE_OPTIONS": "removed", "PATH": "fresh gh stub directory prepended"},
        "probe_self_tests": checks, "real_network": False, "model": None, "browser": None,
        "limitations": ["Stub gh returns a complete fixture and does not measure GitHub access or pagination.",
                        "HTML is parsed, not rendered; browser and PDF correctness are unmeasured.",
                        "Three runs support this host's fixed workload only; no universal performance claim.",
                        "No sample is discarded or retried for a slow or failed result."]}
    # This file is committed to disk before the first measured report CLI starts.
    write_json(output / "registration.json", registration)
    records = []
    for index, trial in enumerate(schedule, 1):
        result_dir = output / "runs" / f"{index:02d}-{trial['task']}-{trial['condition']}-r{trial['repetition']}"
        result_dir.mkdir()
        with tempfile.TemporaryDirectory(prefix="report-benchmark-", dir=output) as temporary:
            root = Path(temporary)
            package = root / "package"
            shutil.copytree(sources[trial["condition"]], package, symlinks=True)
            copy_matches = manifest(package) == frozen[trial["condition"]]
            if not copy_matches:
                raise ValueError("Source drift before measurement; registration retained, no retry")
            bindir = root / "bin"
            bindir.mkdir()
            (bindir / "gh").write_text(stub)
            (bindir / "gh").chmod(0o755)
            datafile, clockfile, report = root / "prs.json", root / "fixed-date.cjs", root / "report.html"
            datafile.write_bytes(fixture_data[trial["count"]])
            clockfile.write_text(DATE_PRELOAD)
            gh_log = root / "gh-calls.jsonl"
            env = os.environ.copy()
            env.pop("NODE_OPTIONS", None)
            env.update(TZ="UTC", PATH=str(bindir) + os.pathsep + env.get("PATH", ""),
                       REPORT_BENCH_FIXTURE=str(datafile), REPORT_BENCH_GH_LOG=str(gh_log))
            command = [node, "--require", str(clockfile), str(package / "scripts/generate-report.js"),
                       "--repo", "sample-lab/service", "--days", "7", "--output", str(report)]
            if trial["task"] == "offline-500":
                command.extend(["--input", str(datafile)])
            started_at = utc_now()
            started_ns = time.perf_counter_ns()
            timed_out = False
            try:
                run = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=TIMEOUT_SECONDS)
                exit_code, stdout, stderr = run.returncode, run.stdout, run.stderr
            except subprocess.TimeoutExpired as error:
                timed_out = True
                exit_code, stdout, stderr = None, stream_text(error.stdout), stream_text(error.stderr)
            finished_ns = time.perf_counter_ns()
            finished_at = utc_now()
            html_data = report.read_bytes() if report.is_file() else b""
            quality = probe(html_data.decode("utf-8", errors="replace"), inputs[trial["count"]])
            calls = [json.loads(line) for line in gh_log.read_text().splitlines()] if gh_log.exists() else []
            expected_calls = 0 if trial["task"] == "offline-500" else 1
            package_unchanged = manifest(package) == frozen[trial["condition"]]
            simple_passed = exit_code == 0 and bool(html_data) and quality["passed"] and len(calls) == expected_calls and package_unchanged
            record = {**trial, "order": index, "command": command, "cwd": str(root),
                "started_at_utc": started_at, "finished_at_utc": finished_at,
                "start_perf_counter_ns": started_ns, "finish_perf_counter_ns": finished_ns,
                "elapsed_seconds": (finished_ns - started_ns) / 1e9,
                "exit": exit_code, "timeout": timed_out, "stdout": stdout, "stderr": stderr,
                "output_bytes": len(html_data), "output_sha256": sha(html_data) if html_data else None,
                "output_file": str((result_dir / "report.html").relative_to(output)) if html_data else None,
                "gh_calls": calls, "expected_gh_call_count": expected_calls, "probes": quality,
                "copy_matches_registration": copy_matches, "package_unchanged": package_unchanged,
                "simple_quality_passed": simple_passed}
            if html_data:
                (result_dir / "report.html").write_bytes(html_data)
            write_json(result_dir / "result.json", record)
            records.append(record)
            write_json(output / "runs.json", records)
            print(json.dumps({k: record[k] for k in ["order", "task", "condition", "repetition", "exit", "elapsed_seconds", "simple_quality_passed"]}), flush=True)
    summary = summarize(records)
    summary["finished_at_utc"] = utc_now()
    summary["original_source_packages_unchanged"] = all(manifest(path) == frozen[k] for k, path in sources.items())
    summary["measurement_gates_passed"] &= summary["original_source_packages_unchanged"]
    write_json(output / "summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["measurement_gates_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
