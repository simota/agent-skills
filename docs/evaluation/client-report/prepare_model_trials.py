#!/usr/bin/env python3
"""Prepare controller manifests; never start a model or an isolated runner.

The output is NOT a worker sandbox. It contains every comparison condition
and must stay outside all worker mounts. A separately approved runner must
verify isolation and materialize only one manifest's worker input and assets.
All source reads use pinned Git objects; the working tree is never copied.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import random
import re
import subprocess
import sys


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def blob(repo: Path, commit: str, path: str) -> bytes:
    return git(repo, "show", f"{commit}:{path}")


def paths(repo: Path, commit: str) -> list[str]:
    return git(repo, "ls-tree", "-r", "--name-only", "-z", commit).decode().split("\0")[:-1]


def metadata(data: bytes) -> tuple[dict, str]:
    """Read the pinned repository's scalar-only frontmatter, fail on drift."""
    text = data.decode("utf-8")
    match = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.S)
    if not match:
        raise ValueError("Missing YAML frontmatter")
    values = {}
    for line in match[1].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, separator, raw = line.partition(":")
        if not separator or key not in {"name", "description"} or key in values:
            raise ValueError("Unsupported frontmatter; review parser instead of guessing")
        raw = raw.strip()
        if raw.startswith('"'):
            value = json.loads(raw)
        elif raw.startswith("'") and raw.endswith("'"):
            value = raw[1:-1].replace("''", "'")
        else:
            if not raw or raw in {"|", ">", "|-", ">-"}:
                raise ValueError("Unsupported multiline frontmatter")
            value = raw
        if not isinstance(value, str):
            raise ValueError("Metadata values must be strings")
        values[key] = value
    if set(values) != {"name", "description"}:
        raise ValueError("Missing name or description")
    return values, match[0]


def catalog(repo: Path, commit: str, source_paths: list[str]) -> list[dict]:
    result = []
    for path in sorted(source_paths):
        parts = PurePosixPath(path).parts
        if parts[-1] != "SKILL.md":
            continue
        if len(parts) == 2:
            scope = "global"
        elif len(parts) == 4 and parts[:2] == (".claude", "skills"):
            scope = "local"
        else:
            continue
        values, _ = metadata(blob(repo, commit, path))
        result.append({**values, "path": f"/skills/{scope}/{parts[-2]}/SKILL.md"})
    return result


def package_manifest(repo: Path, commit: str, source_paths: list[str]) -> list[dict]:
    result = []
    for path in sorted(p for p in source_paths if p.startswith("launch/")):
        data = blob(repo, commit, path)
        entry = git(repo, "ls-tree", commit, "--", path).decode().split()
        result.append({"source_path": path, "mode": entry[0], "git_blob": entry[2],
                       "bytes": len(data), "sha256": digest(data)})
    return result


def validate_preflight(spec: dict, runtime: dict, runtime_root: Path) -> dict:
    if not isinstance(runtime, dict):
        raise ValueError("Runtime evidence must be a JSON object")
    for field in ["assertions", "forbidden_conditions", "evidence"]:
        if not isinstance(runtime.get(field, {}), dict):
            raise ValueError(f"Runtime {field} must be a JSON object")
    blockers = []
    for key in ["model_id", "runner_id", "tokenizer_id"]:
        if not isinstance(runtime.get(key), str) or not runtime[key].strip():
            blockers.append(f"required_runtime_value:{key}")
    if not isinstance(runtime.get("model_settings"), dict) or not runtime["model_settings"]:
        blockers.append("required_runtime_value:model_settings")
    command = runtime.get("runner_command")
    if not isinstance(command, list) or not command or not all(isinstance(x, str) and x for x in command):
        blockers.append("required_runtime_value:runner_command_argv")
    for key in ["authenticated", "isolation_proven"]:
        if runtime.get(key) is not True:
            blockers.append(f"required_true:{key}")
    for key in spec["preflight"]["required_true"]:
        if runtime.get("assertions", {}).get(key) is not True:
            blockers.append(f"required_true:{key}")
    for key in spec["preflight"]["required_false"]:
        if runtime.get("forbidden_conditions", {}).get(key) is not False:
            blockers.append(f"required_false:{key}")
    evidence_results = {}
    for key in spec["preflight"]["required_evidence_files"]:
        item = runtime.get("evidence", {}).get(key)
        valid = isinstance(item, dict) and isinstance(item.get("path"), str)
        valid = valid and isinstance(item.get("sha256"), str) and bool(re.fullmatch(r"[0-9a-f]{64}", item["sha256"]))
        if valid:
            file_path = (runtime_root / item["path"]).resolve()
            valid = file_path.is_file() and digest(file_path.read_bytes()) == item["sha256"]
        evidence_results[key] = {"integrity_verified": bool(valid), "substantive_verification": "external approved auditor required"}
        if not valid:
            blockers.append(f"missing_or_invalid_evidence:{key}")
    heldout = runtime.get("held_out_tasks_manifest")
    heldout_valid = isinstance(heldout, dict) and isinstance(heldout.get("independent_author"), str) and bool(heldout["independent_author"].strip())
    heldout_valid = heldout_valid and isinstance(heldout.get("path"), str) and isinstance(heldout.get("sha256"), str)
    heldout_valid = heldout_valid and bool(re.fullmatch(r"[0-9a-f]{64}", heldout["sha256"]))
    if heldout_valid:
        heldout_path = (runtime_root / heldout["path"]).resolve()
        heldout_valid = heldout_path.is_file() and digest(heldout_path.read_bytes()) == heldout["sha256"]
    if not heldout_valid:
        blockers.append("independent_held_out_tasks_not_registered")
    return {"execution_allowed": not blockers, "blockers": blockers,
            "evidence": evidence_results,
            "model_executed": False, "runner_executed": False,
            "scope": "Completeness/integrity preflight; not an isolation certification."}


def make_schedule(spec: dict) -> list[dict]:
    schedule = []
    groups = [("selection", [x["id"] for x in spec["tasks"]["selection"]], ["A", "B", "C"]),
              ("execution", spec["tasks"]["execution_scenarios"], ["A", "B", "C"]),
              ("end_to_end", spec["tasks"]["end_to_end_scenarios"], ["A", "B", "C"]),
              ("ablation", spec["text_ablation"]["scenario_ids"], spec["text_ablation"]["variants"])]
    for phase, tasks, conditions in groups:
        for task in tasks:
            for condition in conditions:
                for repetition in range(1, spec["schedule"]["repeat_count"] + 1):
                    key = f"{spec['schedule']['seed']}:{phase}:{task}:{condition}:{repetition}"
                    schedule.append({"trial_id": digest(key.encode())[:16], "phase": phase,
                                     "task_id": task, "condition": condition, "repetition": repetition})
    random.Random(spec["schedule"]["seed"]).shuffle(schedule)
    for order, item in enumerate(schedule, 1):
        item["order"] = order
    if len(schedule) != spec["schedule"]["public_trial_count"]:
        raise ValueError("Trial budget does not match schedule")
    return schedule


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def prepare(args: argparse.Namespace) -> dict:
    repo = args.repo.resolve()
    spec_path = args.spec.resolve()
    spec_data = spec_path.read_bytes()
    spec = json.loads(spec_data)
    if spec["executed_model_trials"] != 0:
        raise ValueError("This preparer only handles the unexecuted registration")
    if digest((repo / spec["plan"]["path"]).read_bytes()) != spec["plan"]["sha256"]:
        raise ValueError("Preregistered plan changed; inspect before resuming")
    base = spec["source"]["baseline_commit"]
    candidate = spec["source"]["candidate_commit"]
    for commit in [base, candidate]:
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ValueError("Sources must be exact commit IDs")
        git(repo, "cat-file", "-e", f"{commit}^{{commit}}")
    source_paths = {commit: paths(repo, commit) for commit in [base, candidate]}
    catalogs = {commit: catalog(repo, commit, source_paths[commit]) for commit in [base, candidate]}
    if len(catalogs[base]) != 93 or len(catalogs[candidate]) != 93:
        raise ValueError("Expected the usual 90 global + 3 canonical local skills")
    if sum("/global/" in x["path"] for x in catalogs[base]) != 90:
        raise ValueError("Global/local catalog counts changed")
    if [x for x in catalogs[base] if x["name"] != "launch"] != [x for x in catalogs[candidate] if x["name"] != "launch"]:
        raise ValueError("Non-target catalog drift")
    package_files = {commit: package_manifest(repo, commit, source_paths[commit]) for commit in [base, candidate]}
    _, frontmatter = metadata(blob(repo, candidate, "launch/SKILL.md"))
    runtime = json.loads(args.runtime.read_text()) if args.runtime else spec["runtime_template"]
    preflight = validate_preflight(spec, runtime, args.runtime.resolve().parent if args.runtime else spec_path.parent)
    schedule = make_schedule(spec)
    out = args.out.resolve()
    if out.exists():
        raise ValueError("Output must be a new directory; never overwrite prior trials")
    out.mkdir(parents=True)
    (out / "trials").mkdir()
    tasks = {x["id"]: x for x in spec["tasks"]["selection"] + spec["tasks"]["report_scenarios"]}
    common_mounts = {"source_commit": base,
                    "include": ["90 global skill packages except launch", ".claude/skills/* canonical local packages", "referenced _common/*.md contracts"],
                    "exclude": [".git", "docs/evaluation", "_common/scripts", "repository-wide caches/indexes", "all other trial state"],
                    "requirements": ["Preserve reference resolution inside allowed packages.", "Mount packages read-only.", "Do not mount the host repository or this controller output."]}
    for trial in schedule:
        phase, condition = trial["phase"], trial["condition"]
        task = tasks[trial["task_id"]]
        source_commit = base if condition == "A" else candidate
        available = catalogs[source_commit] if condition != "C" else [x for x in catalogs[base] if x["name"] != "launch"]
        explicit = "/skills/global/launch/SKILL.md" if phase == "execution" and condition != "C" else None
        worker = {"instructions": spec["worker_envelope"][phase], "request": task["user_request"],
                  "available_skills": available, "explicit_skill": explicit,
                  "input_files": task.get("input_files", {}), "initial_state": task.get("initial_state", [])}
        assigned = {"source_commit": None, "files": [], "generated_body": None}
        if condition != "C":
            assigned = {"source_commit": source_commit, "files": package_files[source_commit], "generated_body": None}
        if phase == "ablation":
            worker["shared_asset_entry"] = spec["worker_envelope"]["shared_asset_entry"]
            if condition != "full":
                assigned["files"] = [x for x in package_files[candidate] if x["source_path"].startswith(("launch/scripts/", "launch/templates/"))]
                body = frontmatter + spec["text_ablation"][f"{condition}_body"]
                assigned["generated_body"] = {"path": "/skills/global/launch/SKILL.md", "text": body,
                                              "sha256": digest(body.encode()), "bytes": len(body.encode())}
        manifest = {"schema_version": 1, **trial, "status": "not_executed", "executed_model_trials": 0,
                    "execution_allowed": preflight["execution_allowed"], "spec_sha256": digest(spec_data),
                    "controller_only": True, "common_mount_blueprint": common_mounts,
                    "assigned_package": assigned, "worker_input": worker,
                    "runtime": {k: runtime.get(k) for k in ["model_id", "model_settings", "runner_id", "tokenizer_id"]},
                    "model_seed": spec["schedule"]["seed"] + trial["repetition"] if runtime.get("model_seed_supported") is True else None,
                    "budgets": spec["budgets"], "measurements": spec["measurement"],
                    "outcome": None, "score": None,
                    "handoff_rule": "Pass ONLY worker_input and materialized assigned/common assets to the worker. Keep condition, sources, rubric, and all other manifests private."}
        write_json(out / "trials" / f"{trial['trial_id']}.json", manifest)
    write_json(out / "schedule.json", schedule)
    write_json(out / "preflight.json", preflight)
    write_json(out / "runtime-required.json", spec["runtime_template"])
    summary = {"schema_version": 1, "status": "prepared_not_executed", "model_trials_executed": 0,
               "runner_executed": False, "execution_allowed": preflight["execution_allowed"],
               "public_trials_prepared": len(schedule), "spec_sha256": digest(spec_data),
               "catalog_counts": {"A": len(catalogs[base]), "B": len(catalogs[candidate]), "C": len(catalogs[base]) - 1},
               "blocker_count": len(preflight["blockers"]), "held_out_trials_prepared": 0,
               "output": str(out), "warning": "Controller material is not an isolated worker environment."}
    write_json(out / "summary.json", summary)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--spec", type=Path, default=Path(__file__).with_name("model-evaluation.json"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, help="Approved runtime evidence; no credentials or invented endpoints")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"Preparation failed: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
