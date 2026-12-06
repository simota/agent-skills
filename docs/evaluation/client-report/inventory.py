#!/usr/bin/env python3
"""Reproducible static inventory; not a runtime exposure or capability test."""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import yaml

sys.dont_write_bytecode = True


def sha(data):
    return hashlib.sha256(data).hexdigest()


def measure(data):
    return {"bytes": len(data), "sha256": sha(data), "tokens": None,
            "tokens_status": "unmeasured: no model tokenizer installed"}


def sections(text):
    matches = list(re.finditer(r"^## (.+)$", text, re.M))
    return [{"heading": m.group(1), "line": text.count("\n", 0, m.start()) + 1,
             "text": text[m.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)].strip()}
            for i, m in enumerate(matches)]


def rel(path, root):
    return str(path.relative_to(root))


def files(path, root):
    output = []
    for base, dirs, names in os.walk(path, followlinks=False):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in sorted(dirs + names):
            p = Path(base) / name
            if p.is_symlink():
                output.append({"path": rel(p, root), "kind": "symlink",
                               "target": os.readlink(p), "resolves": p.exists(),
                               "resolved_target": rel(p.resolve(), root) if p.resolve().is_relative_to(root) else "external"})
            elif p.is_file():
                kind = "body" if p.name == "SKILL.md" else "reference" if "reference" in p.parts else "script" if p.suffix in {".py", ".sh", ".js"} else "template" if "templates" in p.parts else "asset"
                output.append({"path": rel(p, root), "kind": kind, **measure(p.read_bytes())})
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = args.repo.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(root / "_common/scripts"))
    spec = importlib.util.spec_from_file_location("contracts", root / "_common/scripts/lint-contracts.py")
    contracts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(contracts)
    graph = contracts.Graph()
    skills = list(contracts.owned_skills())
    names = {p.name for p in skills}
    tests = {rel(p, root): p.read_text() for p in (root / "_common/scripts").glob("test_*.py")}
    items = []
    for path in skills:
        p = path / "SKILL.md"
        data = p.read_bytes()
        text = data.decode("utf-8")
        front_match = re.match(r"\A---\s*\n(.*?)\n---(?:\s*\n|$)", text, re.S)
        front_text = front_match.group(1) if front_match else ""
        front = yaml.safe_load(front_text) or {}
        body = text[front_match.end():] if front_match else text
        sects = sections(text)
        all_files = files(path, root)
        citations = []
        lines = text.splitlines()
        for line, ref in contracts.named_refs(text):
            resolved = contracts.resolve(ref, p)
            citations.append({"line": line, "reference": ref, "context": lines[line - 1],
                              "resolves": resolved is not None,
                              "resolved_path": rel(resolved, root) if resolved and resolved.is_relative_to(root) else None})
        depth_map = {rel(k, root): v for k, v in graph.depths(p).items() if k.is_relative_to(root) and "_common" in k.parts}
        selected = {"selection": [], "workflow": [], "boundaries": [], "verification": [], "references": [], "dependencies": [], "relationships": []}
        patterns = {"selection": r"trigger|dispatch|recipe|mode", "workflow": r"workflow|operating flow|core contract|core rule", "boundaries": r"boundar|constraint", "verification": r"output|verif|quality|complete", "references": r"reference", "dependencies": r"compatibility|tool|operational", "relationships": r"collaboration|hub"}
        for s in sects:
            for key, pattern in patterns.items():
                if re.search(pattern, s["heading"], re.I):
                    selected[key].append(s)
        relationships = sorted({n for n in names if n != path.name and re.search(r"\b"+re.escape(n)+r"\b", text, re.I)})
        body_measures = measure(body.encode())
        metadata_measures = measure(front_text.encode())
        supporting = [f for f in all_files if f["kind"] not in {"body", "symlink"}]
        mirror = None
        if path.parent == root / ".claude/skills":
            other = root / ".agents/skills" / path.name
            mirror_files = files(other, root) if other.exists() else []
            ownmap = {str(Path(f["path"]).relative_to(path.relative_to(root))): (f.get("sha256"), f.get("target")) for f in all_files}
            mirrormap = {str(Path(f["path"]).relative_to(other.relative_to(root))): (f.get("sha256"), f.get("target")) for f in mirror_files}
            mirror = {"path": rel(other, root), "byte_and_symlink_target_identical": ownmap == mirrormap,
                      "file_entries": len(ownmap), "different_entries": sorted(k for k in ownmap.keys() | mirrormap.keys() if ownmap.get(k) != mirrormap.get(k))}
        matching_tests = sorted(n for n, t in tests.items() if f"{path.name}/" in t)
        items.append({
            "name": front.get("name"), "description": front.get("description"),
            "source": rel(path, root), "scope": "project-local" if mirror else "global",
            "frontmatter_keys": sorted(front), "skill_file": {**measure(data), "lines": len(lines)},
            "metadata": metadata_measures, "body": body_measures,
            "supporting_files": {"count": len(supporting), "bytes": sum(f["bytes"] for f in supporting), "tokens": None},
            "files": all_files, "section_index": [{"heading": s["heading"], "line": s["line"]} for s in sects],
            "declared_guidance": selected, "references_from_body": citations,
            "shared_reference_shortest_hops": depth_map,
            "relationships_mentioned": relationships,
            "validation": {"common_entry": "make check", "test_files_with_literal_skill_path": matching_tests,
                           "semantic_coverage": "not established by textual reference mapping"},
            "delivery": {"source": rel(path, root), "global_roots_declared": [] if mirror else ["~/.claude/skills/", "~/.agents/skills/", "~/.gemini/antigravity-cli/skills/"],
                         "mechanism": "byte-identical project mirror" if mirror else "make link-* per-skill symlink", "mirror": mirror,
                         "live_user_installation": "unobserved: host installations are outside this repository snapshot"},
            "exposure": {"metadata": "available to matching host after discovery; static inspection only",
                         "body": "explicit skill selection/read required; not runtime measured",
                         "references": "on-demand named edges only; graph does not prove reads",
                         "actual_input_tokens": None, "duplicate_reads": None, "actual_elapsed_seconds": None},
            "status": {"static_inventory": "complete", "individual_execution": "not run", "selection_accuracy": "unmeasured", "success_rate": "unmeasured",
                       "exceptions": ["Reference resolution reuses the repository checker; shared defects remain possible.",
                                      "Section extraction and literal test references are an index, not a semantic audit.",
                                      "Names appearing in examples are not proven dependencies."]}
        })
    shared = [f for f in files(root / "_common", root) if f["kind"] != "symlink"]
    templates = [f for f in files(root / "_templates", root) if f["kind"] != "symlink"]
    bare_local_references = []
    for item in items:
        for reference in item["references_from_body"]:
            name = reference["reference"]
            if not reference["resolves"] and "/" not in name and name.endswith(".md") and (root / item["source"] / "reference" / name).is_file():
                bare_local_references.append({"skill": item["name"], "line": reference["line"],
                                              "reference": name, "existing_path": str(Path(item["source"]) / "reference" / name)})
    output = {
        "schema_version": 1,
        "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
        "working_tree_status_at_inventory": subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True),
        "method": {"definition": "Static, reproducible source inventory. No agent-runtime results are inferred.",
                   "tokenizer": None, "token_measurement": "unavailable; neither words nor bytes divided by four are reported as measured tokens",
                   "reference_graph": "lint-contracts.py Graph / bounded shortest paths", "encoding": "UTF-8", "symlink_following_for_asset_totals": False,
                   "source_scope": "90 owned global skills plus .claude/skills canonical project-local skills"},
        "totals": {"skills": len(items), "global_skills": sum(i["scope"]=="global" for i in items), "project_local_skills": sum(i["scope"]=="project-local" for i in items),
                   "skill_file_bytes": sum(i["skill_file"]["bytes"] for i in items), "body_bytes": sum(i["body"]["bytes"] for i in items),
                   "metadata_bytes": sum(i["metadata"]["bytes"] for i in items), "supporting_bytes": sum(i["supporting_files"]["bytes"] for i in items),
                   "supporting_files": sum(i["supporting_files"]["count"] for i in items), "common_bytes": sum(f["bytes"] for f in shared),
                   "shared_template_bytes": sum(f["bytes"] for f in templates)},
        "skills": items, "common_files": shared, "shared_templates": templates,
        "static_risks": {
            "bare_local_references": bare_local_references,
            "bare_reference_interpretation": "These file names exist under reference/, not the skill root. A fully qualified Reference Map elsewhere may recover discovery; no runtime failure is inferred.",
            "skills_without_literal_test_path": [i["name"] for i in items if not i["validation"]["test_files_with_literal_skill_path"]],
            "test_path_interpretation": "Generic checkers still cover these skills. A literal-reference search is not test coverage or absence of coverage.",
        },
    }
    (args.output / "inventory.json").write_text(json.dumps(output, ensure_ascii=False, indent=2)+"\n")
    markdown = ["# スキル棚卸し", "", f"基準: `{output['baseline_commit']}`", "", "## 測定の意味", "",
                "これは静的な管理・参照・資産の棚卸しであり、93スキルの実タスク合格を意味しない。本文、付属資料、共有資料を分け、シンボリックリンク経由の重複バイトを加算しない。トークナイザー未導入のためトークン数は未測定。実際のモデル露出、入力トークン、重複読込、時間も未測定。", "", "## 全体", "", "```json", json.dumps(output["totals"], ensure_ascii=False, indent=2), "```", "", "## 各スキル", "", "| スキル | 範囲 | 本文ファイル bytes | 付属資料数 | 付属資料 bytes | 選択条件・手順・参照・関係 |", "| --- | --- | ---: | ---: | ---: | --- |"]
    for i in items:
        markdown.append(f"| {i['name']} | {i['scope']} | {i['skill_file']['bytes']} | {i['supporting_files']['count']} | {i['supporting_files']['bytes']} | inventory.json の同名エントリに本文からの出典行・原文を収録 |")
    markdown.extend(["", "## 管理と配布", "", "共通スキルは `<skill>/SKILL.md` が管理元。Makefile の link-claude / link-codex / link-agy が各CLIルートへスキル単位でsymlinkを作る。共有契約 `_common/` は自動注入されず、各SKILL.mdから名前をたどる。プロジェクト専用は `.claude/skills/` を管理元、`.agents/skills/` をmirrorとする。", "", "| 専用スキル | バイト・symlink一致 | エントリ数 |", "| --- | --- | ---: |"])
    for i in items:
        if i["delivery"]["mirror"]:
            m=i["delivery"]["mirror"]
            markdown.append(f"| {i['name']} | {m['byte_and_symlink_target_identical']} | {m['file_entries']} |")
    markdown.extend(["", "## 静的調査で残るリスク", "", f"`reference/` にのみ存在する裸ファイル名の参照は{len(bare_local_references)}箇所、{len(set(r['skill'] for r in bare_local_references))}スキル。SKILL.mdからの基準ディレクトリとは一致しないが、別箇所のReference Mapで解決できる場合がある。実行失敗は未確認。全箇所をJSONに収録。", "", "独立した .js / .sh / .py 実行資産を持つスキルはlaunch（3本）のみ。残りは本文・参照資料中心であり、コードブロック内の例示は実行資産として加算していない。", "", "## 未調査・未実行・観測不能", "", "- **未実行**: 全スキル個別の自然依頼からの選択・完遂・復旧試験。静的参照の到達性だけで能力を認定しない。", "- **未測定**: tokenizerによるトークン数。実際のモデル入力・重複読み込み・実行時間。", "- **未調査**: 個々の専門資料に書かれた仕様や外部リンクの最新性、全テンプレートの意味的正しさ。", "- **観測不能**: ユーザーの実際のCLIインストールで読まれる版・ハッシュ。本checkoutの実体・symlinkのみ確認。", "- **対応表の限界**: testファイルにスキルパスがあることはsemantic coverageを証明しない。抽出した関連スキル名には例示も含む。", "", "## 再実行", "", "```bash", "python3 inventory.py /path/to/agent-skills /path/to/output", "```", "", "依存はPython 3.10+とPyYAML。参照グラフは対象checkoutの `_common/scripts/lint-contracts.py` を使用するため、その版を固定して実行する。"])
    (args.output / "inventory.md").write_text("\n".join(markdown)+"\n")
    print(json.dumps({"totals": output["totals"], "mirrors": {i['name']:i['delivery']['mirror'] for i in items if i['delivery']['mirror']}, "largest": sorted([(i['name'],i['skill_file']['bytes']) for i in items],key=lambda x:-x[1])[:10]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
