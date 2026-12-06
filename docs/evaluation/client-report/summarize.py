#!/usr/bin/env python3
"""Summarize saved mechanical runs without reclassifying their outcomes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import statistics
import subprocess


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
POSITIVE_FAMILIES = {
    "valid-report", "input-boundary", "time-window", "estimation",
    "template", "html-safety",
}


def spread(values):
    return {"samples": values, "median": statistics.median(values),
            "min": min(values), "max": max(values)}


def summarize(directory):
    registration = json.loads((directory / "registration.json").read_text())
    runs = json.loads((directory / "runs.json").read_text())
    conditions = {slot: name for name, slot in registration["condition_key"].items()}
    result = {"suite_sha256": registration["suite_sha256"], "conditions": {}}
    for slot in sorted({run["slot"] for run in runs}):
        selected = sorted((run for run in runs if run["slot"] == slot),
                          key=lambda run: run["repetition"])
        assert len(selected) == 3
        documents = [json.loads((directory / run["result_file"]).read_text())
                     for run in selected]
        assert all(run["package_unchanged"] for run in selected)
        ids = [case["id"] for case in documents[0]["cases"]]
        assert all([case["id"] for case in doc["cases"]] == ids for doc in documents)
        rows = []
        for i, case_id in enumerate(ids):
            samples = [doc["cases"][i] for doc in documents]
            rows.append({"id": case_id, "family": samples[0]["family"],
                         "positive_input_case": samples[0]["family"] in POSITIVE_FAMILIES,
                         "score_0_or_100": spread([100 if s["pass"] else 0 for s in samples]),
                         "duration_ms": spread([s["duration_ms"] for s in samples]),
                         "pass_samples": [s["pass"] for s in samples],
                         "reasons": [s["reason"] for s in samples],
                         "unsupported_option_in_stderr": [any("Unknown option" in c.get("stderr_excerpt", "")
                                                               for c in s["commands"]) for s in samples]})
        result["conditions"][str(conditions[slot])] = {
            "slot": slot,
            "mechanical_pass_count": spread([doc["summary"]["passed"] for doc in documents]),
            "positive_input_pass_count": spread([sum(c["pass"] and c["family"] in POSITIVE_FAMILIES
                                                      for c in doc["cases"]) for doc in documents]),
            "positive_input_case_count": sum(row["positive_input_case"] for row in rows),
            "case_count": len(rows), "suite_duration_ms": spread([d["duration_ms"] for d in documents]),
            "all_required_checks_pass": all(d["summary"]["all_passed"] for d in documents),
            "package_unchanged": True,
            "case_results": rows,
        }
    return result


def main():
    manifest = json.loads((HERE / "candidate-manifest.json").read_text())
    sizes = {}
    for condition, commit in [("baseline", manifest["baseline_commit"]),
                              ("candidate", manifest["candidate_commit"])]:
        groups = {"package": 0, "skill_md": 0, "references": 0, "scripts": 0, "templates": 0}
        for path, expected in manifest["files"].items():
            data = subprocess.check_output(["git", "-C", str(REPO), "show", f"{commit}:{path}"])
            groups["package"] += len(data)
            for key, match in [("skill_md", path == "launch/SKILL.md"),
                               ("references", path.startswith("launch/reference/")),
                               ("scripts", path.startswith("launch/scripts/")),
                               ("templates", path.startswith("launch/templates/"))]:
                if match:
                    groups[key] += len(data)
            if condition == "candidate":
                assert hashlib.sha256(data).hexdigest() == expected["sha256"]
                assert (REPO / path).read_bytes() == data
        sizes[condition] = groups
    result = {
        "kind": "Mechanical asset evidence; not model task success or quality scores",
        "baseline_commit": manifest["baseline_commit"],
        "candidate_commit": manifest["candidate_commit"],
        "adoption": "not adopted",
        "unmet": ["maximum_safe_integer", "isolated model A/B/C", "selection and end-to-end trials",
                  "text ablation", "actual model exposure and tokens", "real browser/PDF validation"],
        "model_trials_executed": 0,
        "model_metrics": {key: None for key in ["selection_accuracy", "task_completion", "quality",
                                                "rework", "wall_time", "exposed_skill_bytes", "input_tokens"]},
        "static_bytes_not_exposure": sizes,
        "v1": summarize(HERE / "comparison"),
        "v2": summarize(HERE / "comparison-v2"),
        "warning": "All 61 baseline passes contain unsupported-option rejection; they do not establish validation or task completion. Versions are never pooled.",
    }
    (HERE / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    conditions = result["v2"]["conditions"]
    labels = ["baseline", "candidate"]
    lines = ["# 受入評価 v1.1.0: 全ケースの記録", "",
             "各セルは3回の合否中央値（0/100）と、所要時間の中央値［最小–最大］ms。",
             "これは機械的な要求検査であり、モデル能力の品質点ではない。",
             "基準版の61件のpassはすべて未対応オプションの早期拒否を含む。",
             "全試行・失敗理由・旧評価器の結果は results.json と比較ディレクトリに保持する。", "",
             "| ケース | " + " | ".join(labels) + " |", "| --- | " + " | ".join("---" for _ in labels) + " |"]
    for i, row in enumerate(conditions[labels[0]]["case_results"]):
        cells = []
        for label in labels:
            item = conditions[label]["case_results"][i]
            t = item["duration_ms"]
            cells.append(f'{item["score_0_or_100"]["median"]:g}; {t["median"]:.1f} [{t["min"]:.1f}–{t["max"]:.1f}]')
        lines.append("| " + row["id"] + " | " + " | ".join(cells) + " |")
    (HERE / "case-results.md").write_text("\n".join(lines) + "\n")
    print(json.dumps({"static_bytes": sizes,
                      "v2": {k: {field: v[field] for field in ["mechanical_pass_count", "positive_input_pass_count", "all_required_checks_pass"]}
                             for k, v in conditions.items()}}, indent=2))


if __name__ == "__main__":
    main()
