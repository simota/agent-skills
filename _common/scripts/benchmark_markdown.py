#!/usr/bin/env python3
"""Reproduce the frozen Markdown-mask benchmark without third-party tooling.

Run alone, after the test processes have finished. Timing is deliberately not
part of unittest/CI: shared-runner contention is not a correctness failure.
Inputs and baseline are fixed in docs/markdown-verification.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc
import types


ROOT = Path(__file__).resolve().parents[2]
BASELINE = "b17017cb8d32e0334c57fc540bf372989643da39"
SOURCE = "_common/scripts/_markdown.py"
FUNCTIONS = ("without_inline_code", "without_html_comments")
SAMPLES = 7


def git(*args: str, input: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", "-C", str(ROOT), *args], input=input)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def module(source: bytes, name: str) -> types.ModuleType:
    loaded = types.ModuleType(name)
    loaded.__file__ = str(ROOT / SOURCE)
    sys.modules[name] = loaded
    exec(compile(source, loaded.__file__, "exec"), loaded.__dict__)
    return loaded


def baseline_corpus() -> list[tuple[str, str, str]]:
    """Read exact tracked blobs in one Git batch; never follow skill symlinks."""
    entries = []
    for entry in git("ls-tree", "-rz", BASELINE).split(b"\0"):
        if not entry:
            continue
        metadata, path = entry.split(b"\t", 1)
        mode, kind, sha = metadata.split()
        if kind == b"blob" and mode != b"120000" and path.endswith(b".md"):
            entries.append((path.decode("utf-8"), sha.decode("ascii")))
    entries.sort()
    batch = git("cat-file", "--batch", input="".join(sha + "\n" for _, sha in entries).encode())
    offset = 0
    documents = []
    for path, expected_sha in entries:
        end = batch.index(b"\n", offset)
        sha, kind, size = batch[offset:end].split()
        if sha.decode() != expected_sha or kind != b"blob":
            raise ValueError(f"Unexpected Git object for {path}")
        start = end + 1
        offset = start + int(size) + 1
        documents.append((path, expected_sha, batch[start:offset - 1].decode("utf-8")))
    if offset != len(batch):
        raise ValueError("Unconsumed Git batch output")
    return documents


def consume(function, documents: list[str]) -> int:
    # Both functions finish constructing their output before returning. Length
    # checks make failed/incomplete work a failure rather than a fast sample.
    total = 0
    for text in documents:
        output = function(text)
        if len(output) != len(text):
            raise AssertionError("Position-preserving mask changed input length")
        total += len(output)
    return total


def measure_pair(functions: dict, documents: list[str]) -> dict:
    measurements = {name: {"wall_seconds": [], "cpu_seconds": []} for name in functions}
    for function in functions.values():
        consume(function, documents)
    # Alternate order to avoid always placing one implementation after the other.
    names = list(functions)
    for sample in range(SAMPLES):
        for name in names if sample % 2 == 0 else names[::-1]:
            cpu = time.process_time_ns()
            start = time.perf_counter_ns()
            consume(functions[name], documents)
            wall = (time.perf_counter_ns() - start) / 1e9
            cpu = (time.process_time_ns() - cpu) / 1e9
            measurements[name]["wall_seconds"].append(wall)
            measurements[name]["cpu_seconds"].append(cpu)
    for name, data in measurements.items():
        samples = data["wall_seconds"]
        data["median_seconds"] = statistics.median(samples)
        data["min_seconds"] = min(samples)
        data["max_seconds"] = max(samples)
        data["stdev_seconds"] = statistics.stdev(samples)
        # Allocation tracing changes timings: never mix this run into samples.
        tracemalloc.start()
        consume(functions[name], documents)
        _, data["peak_python_bytes"] = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    before, after = measurements["baseline"], measurements["final"]
    return {
        **measurements,
        "median_speedup": before["median_seconds"] / after["median_seconds"],
        "conservative_speedup": before["min_seconds"] / after["max_seconds"],
        "final_over_baseline": after["median_seconds"] / before["median_seconds"],
    }


def output_differences(before, after, corpus) -> list[dict]:
    differences = []
    for path, blob, text in corpus:
        for name in FUNCTIONS:
            old = getattr(before, name)(text)
            new = getattr(after, name)(text)
            if old == new:
                continue
            position = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            lo, hi = max(0, position - 80), position + 160
            differences.append({
                "path": path, "blob": blob, "function": name,
                "first_offset": position, "line": text[:position].count("\n") + 1,
                "baseline_sha256": digest(old.encode()), "final_sha256": digest(new.encode()),
                "input_context": text[lo:hi], "baseline_context": old[lo:hi],
                "final_context": new[lo:hi],
            })
    return differences


def structural_differences(before, after, corpus) -> list[dict]:
    """Compare the other APIs outside the timed position-mask workloads."""
    differences = []
    calls = (("without_fenced_examples", ()), ("fenced_blocks", ()),
             ("markdown_section", ("Recipes",)), ("markdown_section", ("Subcommand Dispatch",)))
    for path, blob, text in corpus:
        for name, arguments in calls:
            old = getattr(before, name)(text, *arguments)
            new = getattr(after, name)(text, *arguments)
            if name == "fenced_blocks":
                old, new = list(old), list(new)
            if old != new:
                old_json, new_json = json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False)
                differences.append({"path": path, "blob": blob, "function": name, "arguments": arguments,
                                    "baseline_sha256": digest(old_json.encode()),
                                    "final_sha256": digest(new_json.encode()),
                                    "baseline_excerpt": old_json[:400], "final_excerpt": new_json[:400]})
    return differences


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="JSON file for all raw measurements")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text('{"status": "incomplete", "accepted": false}\n', encoding="utf-8")
    before_source = git("show", f"{BASELINE}:{SOURCE}")
    after_source = (ROOT / SOURCE).read_bytes()
    before, after = module(before_source, "markdown_before"), module(after_source, "markdown_after")
    result = {
        "baseline_commit": BASELINE,
        "final_head": git("rev-parse", "HEAD").decode().strip(),
        "source_sha256": {"baseline": digest(before_source), "final": digest(after_source)},
        "harness_sha256": digest(Path(__file__).read_bytes()),
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "cpu_count": os.cpu_count(), "workers": 1},
        "method": {"samples": SAMPLES, "warmups": 1, "order": "alternating",
                   "cache": "none", "initialization_timed": False,
                   "peak_allocation": "separate tracemalloc run; not total RSS"},
        "adversarial": [],
    }
    for width in (128, 256, 512):
        text = " ".join("`" * length for length in range(1, width + 1))
        for name in FUNCTIONS:
            print(f"Measuring {name}, {width} distinct runs ({len(text)} characters)", file=sys.stderr)
            functions = {"baseline": getattr(before, name), "final": getattr(after, name)}
            if any(function(text) != text for function in functions.values()):
                raise AssertionError("Adversarial input must be returned unchanged")
            result["adversarial"].append({
                "function": name, "distinct_lengths": width, "characters": len(text),
                "input_sha256": digest(text.encode()), "outputs_equal": True,
                **measure_pair(functions, [text]),
            })
    # Exercise the scanner as well as the valid no-comment fast path. This is
    # supplementary evidence; it does not replace the frozen 512-run workload.
    text = " ".join("`" * length for length in range(1, 513))
    text += "\n\n<!-- hidden -->\n## Recipes\nlive\n"
    functions = {"baseline": before.without_html_comments, "final": after.without_html_comments}
    if functions["baseline"](text) != functions["final"](text):
        raise AssertionError("Comment-present benchmark changed output")
    print("Measuring comment-present scanner path", file=sys.stderr)
    result["comment_present"] = {
        "characters": len(text), "input_sha256": digest(text.encode()),
        "outputs_equal": True, **measure_pair(functions, [text]),
    }
    corpus = baseline_corpus()
    documents = [text for _, _, text in corpus]
    result["corpus"] = {
        "files": len(corpus), "characters": sum(map(len, documents)),
        "manifest_sha256": digest("".join(f"{blob} {path}\n" for path, blob, _ in corpus).encode()),
        "differences": output_differences(before, after, corpus), "timings": {},
    }
    result["corpus"]["structural_differences"] = structural_differences(before, after, corpus)
    for name in FUNCTIONS:
        print(f"Measuring {name} over {len(corpus)} baseline Markdown blobs", file=sys.stderr)
        result["corpus"]["timings"][name] = measure_pair(
            {"baseline": getattr(before, name), "final": getattr(after, name)}, documents)
    target = [row for row in result["adversarial"] if row["distinct_lengths"] == 512]
    result["gates"] = {
        "adversarial_100x": all(row["median_speedup"] >= 100 and row["conservative_speedup"] >= 100
                                for row in target),
        "ordinary_within_2x": all(row["final_over_baseline"] <= 2
                                  for row in result["corpus"]["timings"].values()),
        "corpus_differences_require_review": bool(result["corpus"]["differences"]
                                                  or result["corpus"]["structural_differences"]),
        "source_unchanged_during_run": (ROOT / SOURCE).read_bytes() == after_source,
    }
    result["accepted"] = (
        result["gates"]["adversarial_100x"] and result["gates"]["ordinary_within_2x"]
        and not result["gates"]["corpus_differences_require_review"]
        and result["gates"]["source_unchanged_during_run"]
    )
    result["status"] = "complete"
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["gates"], indent=2))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
