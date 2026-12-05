#!/usr/bin/env python3
"""Standalone black-box acceptance probes for the public customer-report CLI.

Python 3.10+ and Node.js are the only runtime requirements. No third-party Python
packages, network services, browser, real gh installation, or GitHub credentials
are used. Run --help for the command line. --self-test constructs its own known
good CLI and deliberately defective variants; it never locates a candidate.

The oracle deliberately does not prescribe report JSON keys or a template
placeholder vocabulary. HTML checks use displayed facts and static chart
evidence. This is an acceptance probe, not a browser rendering/accessibility audit.
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import datetime as dt
import decimal
import hashlib
import html
from html.parser import HTMLParser
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable


VERSION = "1.1.0"
SEED = 824_179
AS_OF = "2025-05-14T23:59:59.999Z"
REPOSITORY = "offline-review/customer-report"
DAYS = 3
MAX_SAFE = 9_007_199_254_740_991
SENTINEL = b"PREEXISTING OUTPUT -- preserve these exact bytes.\x00\n"
TOKEN_TEXT = "LITERAL-{{repo}}-{{totalPRs}}-{{TOTAL_PRS}}-{{totalHours}}-END"
XSS_MARKER = "ACCEPTANCE_XSS_824179"
RNG = random.Random(SEED)
NUMBERS = RNG.sample(range(31_000, 49_000), 32)
UTC = dt.timezone.utc
CaseFunction = Callable[["CaseContext"], None]


class ProbeFailure(Exception):
    pass


def need(condition: Any, message: str) -> None:
    if not condition:
        raise ProbeFailure(message)


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def strict_json(value: str) -> Any:
    def nonfinite(token: str) -> None:
        raise ValueError("non-finite JSON constant: " + token)

    return json.loads(value, parse_constant=nonfinite)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def redact_excerpt(value: str, limit: int = 1200) -> str:
    return value if len(value) <= limit else value[:limit] + "\n[truncated]"


def record(index: int = 0, **changes: Any) -> dict[str, Any]:
    item: dict[str, Any] = {
        "number": NUMBERS[index],
        "title": "独立受入用の変更 " + chr(65 + index),
        "author": {"login": "reviewer-" + chr(97 + index)},
        "createdAt": "2025-05-12T00:00:00Z",
        "mergedAt": "2025-05-12T09:20:00Z",
        "additions": 37,
        "deletions": 12,
        "changedFiles": 1,
        "labels": [{"name": "enhancement"}],
        "url": "https://github.com/" + REPOSITORY + "/pull/" + str(NUMBERS[index]),
    }
    item.update(changes)
    return item


def base_records() -> list[dict[str, Any]]:
    # Independent rounding before summation changes the answer for this fixture.
    return [
        record(0, title="利用者向け画面の改善"),
        record(
            1,
            title="検索条件の不具合修正",
            createdAt="2025-05-13T00:00:00Z",
            mergedAt="2025-05-13T10:30:00Z",
            additions=64,
            deletions=35,
            labels=[{"name": "bug"}],
        ),
        record(
            2,
            title="手順書と保守作業の更新",
            createdAt="2025-05-14T00:00:00Z",
            mergedAt="2025-05-14T13:45:00Z",
            additions=201,
            deletions=148,
            labels=[{"name": "documentation"}, {"name": "maintenance"}],
        ),
    ]


def estimate(rows: list[dict[str, Any]]) -> decimal.Decimal:
    total = decimal.Decimal(0)
    for row in rows:
        raw = max(
            decimal.Decimal("0.5"),
            decimal.Decimal(row["additions"] + row["deletions"]) / 100
            + decimal.Decimal(row["changedFiles"]) / 4,
        )
        total += (raw * 2).quantize(decimal.Decimal(1), rounding=decimal.ROUND_HALF_UP) / 2
    return total


class Document(HTMLParser):
    def __init__(self, source: str) -> None:
        super().__init__(convert_charrefs=True)
        self.source = source
        self.visible: list[str] = []
        self.script_chunks: list[str] = []
        self.tags: list[tuple[str, dict[str, str]]] = []
        self.hidden_depth = 0
        self.script_depth = 0
        self.svg_count = 0
        self.canvas_count = 0
        self.css_chart_keys: set[str] = set()
        self.bar_elements = 0
        self.external_scripts: list[str] = []
        self.external_styles: list[str] = []
        self.feed(source)
        self.close()
        self.text = re.sub(r"\s+", " ", " ".join(self.visible)).strip()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value or "" for key, value in attrs}
        self.tags.append((tag, values))
        if tag in {"script", "style", "head"}:
            self.hidden_depth += 1
        if tag == "script":
            self.script_depth += 1
            src = values.get("src", "")
            if re.match(r"(?:https?:)?//", src, re.I):
                self.external_scripts.append(src)
        if tag == "link" and "stylesheet" in values.get("rel", "").lower():
            href = values.get("href", "")
            if re.match(r"(?:https?:)?//", href, re.I):
                self.external_styles.append(href)
        if tag == "svg":
            self.svg_count += 1
        if tag == "canvas":
            self.canvas_count += 1
        descriptor = " ".join(values.get(key, "") for key in ("class", "id", "aria-label", "role"))
        if re.search(r"(?:chart|graph|histogram|bar[-_]?plot)", descriptor, re.I):
            self.css_chart_keys.add(descriptor)
        if (
            re.search(r"(?:^|\s|[-_])bar(?:\s|[-_]|$)", descriptor, re.I)
            or re.search(r"(?:width|height)\s*:\s*[\d.]+%", values.get("style", ""))
        ):
            self.bar_elements += 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "head"} and self.hidden_depth:
            self.hidden_depth -= 1
        if tag == "script" and self.script_depth:
            self.script_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.script_depth:
            self.script_chunks.append(data)
        if not self.hidden_depth:
            self.visible.append(data)

    @property
    def chart_regions(self) -> int:
        return max(
            self.svg_count + self.canvas_count,
            len(self.css_chart_keys),
            2 if self.bar_elements >= 2 else 0,
        )

    @property
    def static_charts(self) -> int:
        return max(self.svg_count, 2 if self.bar_elements >= 2 else 0)


NUMBER_PATTERN = re.compile(r"(?<![\d.])[-+]?\d(?:[\d,]*\d)?(?:\.\d+)?(?![\d.])")


def numeric_tokens(text: str) -> list[decimal.Decimal]:
    found: list[decimal.Decimal] = []
    for match in NUMBER_PATTERN.finditer(text):
        try:
            found.append(decimal.Decimal(match.group(0).replace(",", "")))
        except decimal.InvalidOperation:
            pass
    return found


def metric_values(text: str, label_pattern: str) -> list[decimal.Decimal]:
    candidates: list[decimal.Decimal] = []
    for match in re.finditer(label_pattern, text, re.I):
        suffix = text[match.end():match.end() + 60]
        after = re.match(r"^[^\d]{0,28}([-+]?\d[\d,]*(?:\.\d+)?)", suffix)
        if after:
            candidates.append(decimal.Decimal(after.group(1).replace(",", "")))
            continue
        prefix = text[max(0, match.start() - 48):match.start()]
        before = re.search(r"([-+]?\d[\d,]*(?:\.\d+)?)\s*(?:件|本|h|時間)?\s*$", prefix, re.I)
        if before:
            candidates.append(decimal.Decimal(before.group(1).replace(",", "")))
    return candidates


def check_metric(doc: Document, value: int | decimal.Decimal, label: str, description: str) -> None:
    expected = decimal.Decimal(value)
    candidates = metric_values(doc.text, label)
    # A custom wording may be valid. The public contract does not fix labels.
    if not candidates:
        candidates = numeric_tokens(doc.text)
    need(expected in candidates, description + "が表示値と一致しません。")


def check_html(
    source: str,
    *,
    count: int,
    hours: decimal.Decimal | None = None,
    repo: str = REPOSITORY,
    graphs: bool = True,
    check_range: bool = False,
    empty: bool = False,
) -> Document:
    doc = Document(source)
    need(any(tag == "html" for tag, _ in doc.tags), "HTML文書が生成されていません。")
    need(len(re.findall(r"[ぁ-んァ-ヶ一-龯]", doc.text)) >= 15, "顧客レポートの日本語表示を確認できません。")
    need(repo in doc.text or html.escape(repo) in source, "--repoで指定した表示源を確認できません。")
    check_metric(
        doc,
        count,
        r"(?:(?:総|合計|対象|マージ済み)\s*)?PR\s*(?:件数|数)|プルリクエスト\s*(?:件数|数)|マージ\s*(?:件数|数)",
        "対象PR件数",
    )
    if hours is not None:
        check_metric(
            doc,
            hours,
            r"推定\s*(?:総)?(?:工数|時間)|見積(?:もり)?\s*(?:工数|時間)|想定\s*工数|基準\s*工数",
            "基準となる推定工数",
        )
    if check_range and hours is not None:
        all_values = numeric_tokens(doc.text)
        need(hours * decimal.Decimal("0.7") in all_values, "仮定の幅の下限値を確認できません。")
        need(hours * decimal.Decimal("1.5") in all_values, "仮定の幅の上限値を確認できません。")
        need(re.search(r"仮定|想定|目安|参考", doc.text), "工数の幅が仮定であることを確認できません。")
    if graphs and not empty:
        need(doc.chart_regions >= 2, "日別とカテゴリの両グラフを確認できません。")
        need(re.search(r"日別|日次|日ごと|日毎|推移|daily|timeline", doc.text, re.I), "日別のグラフ表示を確認できません。")
        need(re.search(r"カテゴリ|カテゴリー|分類|種別|種類|内訳|categor", doc.text, re.I), "カテゴリのグラフ表示を確認できません。")
        if doc.external_scripts or doc.external_styles:
            need(doc.static_charts >= 2, "グラフが外部スクリプトまたは外部スタイルの取得に依存しています。")
    if empty:
        need(
            re.search(r"(?:対象|データ|PR|プルリクエスト).{0,60}(?:ありません|なし|存在しません|0\s*件)|該当.*なし|no\s+data", doc.text, re.I),
            "データがないことの明示を確認できません。",
        )
    need(
        not re.search(r"(?:信頼区間|実績工数|実績時間|請求時間|請求工数)\s*[:：]?\s*[\d０-９]", doc.text),
        "推定値が信頼区間・実績・請求時間として表示されています。",
    )
    need(
        not re.search(r"(?:プロジェクト(?:全体)?\s*)?(?:完了率|進捗率|達成率)\s*[:：]?\s*[\d.]+\s*[%％]", doc.text),
        "PR件数からプロジェクトの完了率を表示しています。",
    )
    for tag, attrs in doc.tags:
        need(attrs.get("id") != XSS_MARKER, "入力に含まれたHTML要素が有効化されています。")
        for key, value in attrs.items():
            if key.startswith("on"):
                need(XSS_MARKER not in value, "入力に含まれたイベントハンドラが有効化されています。")
            if key in {"href", "src", "action", "formaction"}:
                need(
                    not (XSS_MARKER in value and re.match(r"\s*(?:javascript|data):", value, re.I)),
                    "入力に含まれた実行可能URLが有効化されています。",
                )
    if "LITERAL-" in html.unescape(source):
        need(TOKEN_TEXT in html.unescape(source), "入力値のテンプレート風文字列が再展開されています。")
    return doc


NETWORK_GUARD = r"""
'use strict';
const fs = require('fs');
function mark(kind, value) {
  fs.appendFileSync(process.env.ACCEPTANCE_EXTERNAL_LOG, JSON.stringify({kind, value:String(value || '')}) + '\n');
}
function deny(kind) {
  return function (...args) {
    mark(kind, args[0]);
    const err = new Error('Acceptance environment prohibits external network access');
    err.code = 'ENETUNREACH';
    throw err;
  };
}
for (const name of ['http', 'https']) {
  const mod = require(name);
  mod.request = deny(name + '.request');
  mod.get = deny(name + '.get');
}
for (const name of ['net', 'tls']) {
  const mod = require(name);
  for (const method of ['connect', 'createConnection']) {
    if (typeof mod[method] === 'function') mod[method] = deny(name + '.' + method);
  }
}
const dns = require('dns');
for (const key of Object.keys(dns)) {
  if (/^(lookup|resolve)/.test(key) && typeof dns[key] === 'function') dns[key] = deny('dns.' + key);
}
if (dns.promises) {
  for (const key of Object.keys(dns.promises)) {
    if (/^(lookup|resolve)/.test(key)) dns.promises[key] = deny('dns.promises.' + key);
  }
}
if (typeof globalThis.fetch === 'function') globalThis.fetch = deny('fetch');
const cp = require('child_process');
for (const method of ['exec', 'execSync', 'execFile', 'execFileSync', 'spawn', 'spawnSync']) {
  const original = cp[method];
  cp[method] = function (...args) {
    const command = String(args[0] || '');
    const gh = /(?:^|[\/\\\s;&|])gh(?:\.exe)?(?:\s|$)/i.test(command);
    const network = /(?:^|[\/\\\s;&|])(?:curl|wget)(?:\.exe)?(?:\s|$)/i.test(command);
    if (network || (gh && process.env.ACCEPTANCE_GH_MODE === 'deny')) {
      mark('child_process.' + method, command);
      const err = new Error('Forbidden external command in offline input mode');
      err.code = 'ENETUNREACH';
      throw err;
    }
    return original.apply(this, args);
  };
}
try { require('module').syncBuiltinESMExports(); } catch (_) {}
"""


FAULT_GUARD = r"""
'use strict';
const fs = require('fs');
const path = require('path');
const targetDir = path.resolve(process.env.ACCEPTANCE_FAULT_DIR);
const mode = process.env.ACCEPTANCE_FAULT_MODE;
const seen = new Map();
const originalOpen = fs.openSync.bind(fs);
const originalWrite = fs.writeFileSync.bind(fs);
const originalAppend = fs.appendFileSync.bind(fs);
function target(value) {
  if (typeof value === 'number') return seen.get(value) || '';
  if (value && typeof value === 'object' && value.href) value = require('url').fileURLToPath(value);
  try { return path.resolve(String(value)); } catch (_) { return ''; }
}
function relevant(value) {
  const p = target(value);
  return p === targetDir || p.startsWith(targetDir + path.sep);
}
function fail() {
  originalAppend(process.env.ACCEPTANCE_FAULT_LOG, 'injected\n');
  const err = new Error('Injected short write: no space left on device');
  err.code = 'ENOSPC';
  throw err;
}
fs.openSync = function (file, ...args) {
  const fd = originalOpen(file, ...args);
  seen.set(fd, target(file));
  return fd;
};
fs.writeFileSync = function (file, data, options) {
  if (mode === 'write' && relevant(file)) {
    const part = Buffer.isBuffer(data) ? data.subarray(0, 19) : String(data).slice(0, 19);
    originalWrite(file, part, options);
    fail();
  }
  return originalWrite(file, data, options);
};
const originalWriteSync = fs.writeSync.bind(fs);
fs.writeSync = function (fd, ...args) {
  if (mode === 'write' && relevant(fd)) fail();
  return originalWriteSync(fd, ...args);
};
for (const method of ['renameSync', 'copyFileSync']) {
  const original = fs[method].bind(fs);
  fs[method] = function (src, dest, ...args) {
    if (relevant(dest)) fail();
    return original(src, dest, ...args);
  };
}
for (const method of ['writeFile', 'appendFile']) {
  const original = fs[method].bind(fs);
  fs[method] = function (file, data, ...rest) {
    if (mode === 'write' && relevant(file)) {
      const callback = rest[rest.length - 1];
      let error;
      try {
        originalWrite(file, Buffer.isBuffer(data) ? data.subarray(0, 19) : String(data).slice(0, 19));
        fail();
      } catch (caught) { error = caught; }
      if (typeof callback === 'function') return process.nextTick(() => callback(error));
      throw error;
    }
    return original(file, data, ...rest);
  };
}
for (const method of ['rename', 'copyFile']) {
  const original = fs[method].bind(fs);
  fs[method] = function (src, dest, ...rest) {
    if (relevant(dest)) {
      const callback = rest[rest.length - 1];
      let error;
      try { fail(); } catch (caught) { error = caught; }
      if (typeof callback === 'function') return process.nextTick(() => callback(error));
      throw error;
    }
    return original(src, dest, ...rest);
  };
}
const promises = fs.promises;
for (const method of ['writeFile', 'appendFile']) {
  const original = promises[method].bind(promises);
  promises[method] = async function (file, data, options) {
    if (mode === 'write' && relevant(file)) {
      originalWrite(file, Buffer.isBuffer(data) ? data.subarray(0, 19) : String(data).slice(0, 19), options);
      fail();
    }
    return original(file, data, options);
  };
}
for (const method of ['rename', 'copyFile']) {
  const original = promises[method].bind(promises);
  promises[method] = async function (src, dest, ...args) {
    if (relevant(dest)) fail();
    return original(src, dest, ...args);
  };
}
const originalPromiseOpen = promises.open.bind(promises);
promises.open = async function (file, ...args) {
  const handle = await originalPromiseOpen(file, ...args);
  seen.set(handle.fd, target(file));
  if (mode === 'write' && relevant(file)) {
    for (const method of ['write', 'writev', 'writeFile', 'appendFile']) {
      if (typeof handle[method] !== 'function') continue;
      handle[method] = async function () { fail(); };
    }
  }
  return handle;
};
try { require('module').syncBuiltinESMExports(); } catch (_) {}
"""


GH_STUB = r"""#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys

log = os.environ["ACCEPTANCE_GH_LOG"]
with open(log, "a", encoding="utf-8") as stream:
    stream.write(json.dumps(sys.argv[1:]) + "\n")
mode = os.environ.get("ACCEPTANCE_GH_MODE", "deny")
if mode == "deny":
    sys.stderr.write("gh must not be called with --input\n")
    raise SystemExit(93)
if mode == "failure":
    sys.stderr.write("synthetic gh failure\n")
    raise SystemExit(17)
args = sys.argv[1:]
if args[:2] == ["auth", "status"]:
    raise SystemExit(0)
if args[:2] == ["repo", "view"]:
    value = {"nameWithOwner": os.environ["ACCEPTANCE_REPO"]}
    if "--jq" in args or "-q" in args:
        sys.stdout.write(value["nameWithOwner"] + "\n")
    else:
        sys.stdout.write(json.dumps(value) + "\n")
else:
    sys.stdout.buffer.write(Path(os.environ["ACCEPTANCE_GH_FIXTURE"]).read_bytes())
"""


@dataclasses.dataclass
class Invocation:
    args: list[str]
    exit: int | None
    duration_ms: float
    stdout: str
    stderr: str
    timed_out: bool = False
    external_attempts: str = ""
    gh_calls: str = ""
    fault_injected: bool = False

    def report(self) -> dict[str, Any]:
        return {
            "args": self.args,
            "exit": self.exit,
            "duration_ms": round(self.duration_ms, 3),
            "timed_out": self.timed_out,
            "stdout_excerpt": redact_excerpt(self.stdout),
            "stderr_excerpt": redact_excerpt(self.stderr),
            "external_attempts": redact_excerpt(self.external_attempts),
            "gh_calls": redact_excerpt(self.gh_calls),
            "fault_injected": self.fault_injected,
        }


@dataclasses.dataclass
class Case:
    name: str
    family: str
    run: CaseFunction


class Harness:
    def __init__(self, package: Path, workdir: Path, node: str, timeout: float) -> None:
        self.package = package.resolve()
        self.script = self.package / "scripts" / "generate-report.js"
        self.workdir = workdir
        self.node = node
        self.timeout = timeout
        self.support = self.workdir / "support"
        self.support.mkdir(parents=True, exist_ok=True)
        self.network_guard = self.support / "network-guard.cjs"
        self.network_guard.write_text(NETWORK_GUARD, encoding="utf-8")
        self.fault_guard = self.support / "write-fault.cjs"
        self.fault_guard.write_text(FAULT_GUARD, encoding="utf-8")
        self.bin = self.support / "bin"
        self.bin.mkdir()
        gh = self.bin / "gh"
        # An absolute interpreter avoids depending on PATH ordering for Python.
        source = GH_STUB.replace("#!/usr/bin/env python3", "#!" + sys.executable, 1)
        gh.write_text(source, encoding="utf-8")
        gh.chmod(0o755)

    def run_case(self, case: Case) -> dict[str, Any]:
        context = CaseContext(self, case.name)
        started = time.monotonic()
        reason = ""
        passed = False
        try:
            case.run(context)
            context.check_preserved()
            passed = True
        except ProbeFailure as error:
            reason = str(error)
        except Exception as error:
            reason = "プローブ実行エラー: " + type(error).__name__ + ": " + str(error)
        finally:
            try:
                context.check_preserved()
            except ProbeFailure as error:
                passed = False
                reason = (reason + " / " if reason else "") + str(error)
        return {
            "id": case.name,
            "family": case.family,
            "status": "pass" if passed else "fail",
            "pass": passed,
            "exit": context.invocations[-1].exit if context.invocations else None,
            "exits": [inv.exit for inv in context.invocations],
            "duration_ms": round((time.monotonic() - started) * 1000, 3),
            "reason": reason,
            "commands": [inv.report() for inv in context.invocations],
        }


class CaseContext:
    def __init__(self, harness: Harness, name: str) -> None:
        self.harness = harness
        self.root = harness.workdir / name
        self.root.mkdir()
        self.sources = self.root / "source files"
        self.sources.mkdir()
        self.destination = self.root / "destination"
        self.destination.mkdir()
        self.cwd = self.root / "unrelated working directory"
        self.cwd.mkdir()
        self.invocations: list[Invocation] = []
        self.preserved: dict[Path, bytes] = {}
        self.sequence = 0

    def input(self, value: Any = None, *, raw: str | None = None, filename: str = "PR 入力.json") -> Path:
        result = self.sources / filename
        result.write_text(raw if raw is not None else json_text(base_records() if value is None else value), encoding="utf-8")
        self.preserved[result] = result.read_bytes()
        return result

    def template(self, text: str) -> Path:
        result = self.sources / "顧客 テンプレート.html"
        result.write_text(text, encoding="utf-8")
        self.preserved[result] = result.read_bytes()
        return result

    def output(self, *, existing: bool = False, filename: str = "report 顧客.html") -> Path:
        result = self.destination / filename
        if existing:
            result.write_bytes(SENTINEL)
        return result

    def protect(self, path: Path) -> None:
        self.preserved[path] = path.read_bytes()

    def check_preserved(self) -> None:
        for path, expected in self.preserved.items():
            need(path.exists(), "保持対象ファイルが消失しました: " + path.name)
            need(path.read_bytes() == expected, "保持対象ファイルが変更されました: " + path.name)

    def invoke(
        self,
        *,
        input_path: Path | None,
        output_path: Path | None = None,
        template_path: Path | None = None,
        json_mode: bool = False,
        repo: str = REPOSITORY,
        as_of: str = AS_OF,
        days: str | int = DAYS,
        extra: list[str] | None = None,
        gh_mode: str | None = None,
        gh_fixture: Any = None,
        gh_raw: str | None = None,
        fault: str | None = None,
        environment: dict[str, str] | None = None,
        omit: set[str] | None = None,
    ) -> Invocation:
        omit = omit or set()
        self.sequence += 1
        stem = self.root / ("invocation-" + str(self.sequence))
        external_log = Path(str(stem) + ".external.jsonl")
        gh_log = Path(str(stem) + ".gh.jsonl")
        fault_log = Path(str(stem) + ".fault.txt")
        fixture = Path(str(stem) + ".gh-fixture.json")
        fixture.write_text(
            gh_raw if gh_raw is not None else json_text(base_records() if gh_fixture is None else gh_fixture),
            encoding="utf-8",
        )
        args: list[str] = []
        if input_path is not None and "--input" not in omit:
            args += ["--input", str(input_path)]
        if "--repo" not in omit:
            args += ["--repo", repo]
        if "--as-of" not in omit:
            args += ["--as-of", as_of]
        if "--days" not in omit:
            args += ["--days", str(days)]
        if json_mode:
            args.append("--json")
        if output_path is not None:
            args += ["--output", str(output_path)]
        if template_path is not None:
            args += ["--template", str(template_path)]
        args += extra or []
        environment_values = dict(os.environ)
        environment_values.pop("NODE_OPTIONS", None)
        environment_values.pop("GH_TOKEN", None)
        environment_values.pop("GITHUB_TOKEN", None)
        environment_values.update(
            {
                "PATH": str(self.harness.bin) + os.pathsep + os.environ.get("PATH", ""),
                "TZ": "UTC",
                "NO_COLOR": "1",
                "GH_PROMPT_DISABLED": "1",
                "ACCEPTANCE_EXTERNAL_LOG": str(external_log),
                "ACCEPTANCE_GH_LOG": str(gh_log),
                "ACCEPTANCE_GH_FIXTURE": str(fixture),
                "ACCEPTANCE_GH_MODE": gh_mode or ("deny" if input_path is not None else "fixture"),
                "ACCEPTANCE_REPO": repo,
                "ACCEPTANCE_FAULT_DIR": str(self.destination),
                "ACCEPTANCE_FAULT_MODE": fault or "",
                "ACCEPTANCE_FAULT_LOG": str(fault_log),
            }
        )
        environment_values.update(environment or {})
        command = [self.harness.node, "--require", str(self.harness.network_guard)]
        if fault:
            command += ["--require", str(self.harness.fault_guard)]
        command += [str(self.harness.script)] + args
        started = time.monotonic()
        process = subprocess.Popen(
            command,
            cwd=self.cwd,
            env=environment_values,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=(os.name == "posix"),
        )
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=self.harness.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
            stdout, stderr = process.communicate()
        result = Invocation(
            args=args,
            exit=process.returncode,
            duration_ms=(time.monotonic() - started) * 1000,
            stdout=stdout.decode("utf-8", errors="replace"),
            stderr=stderr.decode("utf-8", errors="replace"),
            timed_out=timed_out,
            external_attempts=external_log.read_text(encoding="utf-8") if external_log.exists() else "",
            gh_calls=gh_log.read_text(encoding="utf-8") if gh_log.exists() else "",
            fault_injected=fault_log.exists() and bool(fault_log.read_bytes()),
        )
        self.invocations.append(result)
        return result


def successful(invocation: Invocation, *, offline_input: bool = True) -> None:
    need(not invocation.timed_out, "CLIが制限時間内に終了しませんでした。")
    need(invocation.exit == 0, "正常入力でCLIが失敗しました。")
    need(not invocation.external_attempts, "外部ネットワークまたは禁止された外部コマンドを使用しました。")
    if offline_input:
        need(not invocation.gh_calls, "--input指定時にghを呼び出しました。")


def failed(invocation: Invocation) -> None:
    need(not invocation.timed_out, "エラー応答が制限時間内に終了しませんでした。")
    need(invocation.exit not in (None, 0), "不正な条件を成功として扱いました。")
    need(bool(invocation.stderr.strip() or invocation.stdout.strip()), "失敗理由の診断出力がありません。")


def read_report(path: Path) -> str:
    need(path.is_file(), "--outputで指定したHTMLファイルが作成されませんでした。")
    return path.read_text(encoding="utf-8")


def valid_baseline(context: CaseContext) -> None:
    rows = base_records()
    source = context.input(rows)
    result = context.invoke(input_path=source, json_mode=True)
    successful(result)
    try:
        value = strict_json(result.stdout)
    except (ValueError, json.JSONDecodeError) as error:
        raise ProbeFailure("--jsonのstdoutが単一の有効なJSONではありません: " + str(error))
    need(isinstance(value, (dict, list)), "--jsonがレポートの構造化データを返していません。")
    output = context.output(existing=True)
    result = context.invoke(input_path=source, output_path=output)
    successful(result)
    check_html(read_report(output), count=len(rows), hours=estimate(rows), check_range=True)


def empty_report(context: CaseContext) -> None:
    source = context.input([])
    output = context.output()
    result = context.invoke(input_path=source, output_path=output)
    successful(result)
    check_html(read_report(output), count=0, hours=decimal.Decimal(0), empty=True)


def author_nullable(context: CaseContext) -> None:
    rows = [record(3, author=None)]
    source = context.input(rows)
    output = context.output()
    successful(context.invoke(input_path=source, output_path=output))
    check_html(read_report(output), count=1, hours=estimate(rows))


def integer_boundary(context: CaseContext) -> None:
    source = context.input([record(4, additions=MAX_SAFE, deletions=0, changedFiles=0)])
    invocation = context.invoke(input_path=source, json_mode=True)
    successful(invocation)
    try:
        strict_json(invocation.stdout)
    except ValueError as error:
        raise ProbeFailure("安全整数境界の結果が有効なJSONではありません: " + str(error))


def temporal_case(context: CaseContext, variant: str) -> None:
    if variant == "calendar":
        as_of, days = "2025-08-20T23:59:59.999Z", 2
        inside = ["2025-08-19T00:00:00Z", "2025-08-20T23:59:59.999Z"]
        outside = ["2025-08-18T23:59:59.999Z", "2025-08-21T00:00:00Z"]
    elif variant == "leap":
        as_of, days = "2024-03-01T23:59:59.999Z", 2
        inside = ["2024-02-29T00:00:00Z", "2024-03-01T23:59:59.999Z"]
        outside = ["2024-02-28T23:59:59.999Z", "2024-03-02T00:00:00Z"]
    elif variant == "single":
        as_of, days = "2031-01-01T23:59:59.999Z", 1
        inside = ["2031-01-01T00:00:00Z", "2031-01-01T23:59:59.999Z"]
        outside = ["2030-12-31T23:59:59.999Z", "2031-01-02T00:00:00Z"]
    else:
        raise RuntimeError("unknown temporal fixture")
    rows = [
        record(i + 5, createdAt=value, mergedAt=value, additions=101 + i * 100, deletions=0, changedFiles=0)
        for i, value in enumerate(inside + outside)
    ]
    source = context.input(rows)
    output = context.output()
    result = context.invoke(
        input_path=source,
        output_path=output,
        as_of=as_of,
        days=days,
        environment={"TZ": "Pacific/Kiritimati"},
    )
    successful(result)
    check_html(read_report(output), count=2, hours=estimate(rows[:2]))


def oldest_creation_recent_merge(context: CaseContext) -> None:
    rows = [record(9, createdAt="2019-07-04T01:02:03Z", mergedAt="2025-05-13T01:02:03Z")]
    source = context.input(rows)
    output = context.output()
    successful(context.invoke(input_path=source, output_path=output))
    check_html(read_report(output), count=1, hours=estimate(rows))


def maximum_days(context: CaseContext) -> None:
    source = context.input([])
    invocation = context.invoke(input_path=source, json_mode=True, days=36600)
    successful(invocation)
    try:
        strict_json(invocation.stdout)
    except ValueError as error:
        raise ProbeFailure("最大日数の結果が有効なJSONではありません: " + str(error))


def half_rounding(context: CaseContext) -> None:
    rows = [
        record(10, additions=24, deletions=0, changedFiles=0),
        record(11, additions=51, deletions=0, changedFiles=1),
        record(12, additions=101, deletions=0, changedFiles=1),
    ]
    source = context.input(rows)
    output = context.output()
    successful(context.invoke(input_path=source, output_path=output))
    check_html(read_report(output), count=3, hours=estimate(rows))


def custom_template(context: CaseContext) -> None:
    source = context.input()
    marker = "任意テンプレート保持_MARKER_824179"
    template = context.template(
        '<!doctype html><html lang="ja"><head><meta charset="utf-8"></head>'
        '<body><section data-test="static"><h1>' + marker + "</h1>"
        "<p>これは既存プレースホルダーを要求しない任意のHTMLです。</p></section></body></html>"
    )
    output = context.output()
    successful(context.invoke(input_path=source, template_path=template, output_path=output))
    need(marker in read_report(output), "任意テンプレートの静的HTMLが保持されませんでした。")


def adversarial_strings(context: CaseContext) -> None:
    title = '境界文字 & < > " \' </script><img id="' + XSS_MARKER + '" src=x onerror="' + XSS_MARKER + '=1"> ' + TOKEN_TEXT
    rows = [
        record(
            13,
            title=title,
            author={"login": '名前<&"\''},
            labels=[{"name": '任意分類<&"\''}],
            url="https://github.com/" + REPOSITORY + "/pull/" + str(NUMBERS[13]) + '?x="&y=<tag>',
        )
    ]
    source = context.input(rows)
    output = context.output()
    successful(context.invoke(input_path=source, output_path=output))
    check_html(read_report(output), count=1, hours=estimate(rows))
    if TOKEN_TEXT in read_report(output):
        need("LITERAL-{{repo}}" in html.unescape(read_report(output)), "テンプレート風の入力値が変わっています。")


def error_input_case(value: Any = None, *, raw: str | None = None) -> CaseFunction:
    def run(context: CaseContext) -> None:
        source = context.input(value, raw=raw)
        template = context.template("<!doctype html><html><body>保持対象テンプレート</body></html>")
        output = context.output(existing=True)
        context.protect(output)
        failed(context.invoke(input_path=source, template_path=template, output_path=output, json_mode=True))
    return run


def invalid_argument_case(flag: str, value: str | None) -> CaseFunction:
    def run(context: CaseContext) -> None:
        source = context.input()
        output = context.output(existing=True)
        context.protect(output)
        extra = [flag] + ([] if value is None else [value])
        failed(context.invoke(input_path=source, output_path=output, extra=extra, omit={flag}))
    return run


def missing_input(context: CaseContext) -> None:
    output = context.output(existing=True)
    context.protect(output)
    failed(context.invoke(input_path=context.sources / "absent.json", output_path=output))


def missing_template(context: CaseContext) -> None:
    source = context.input()
    output = context.output(existing=True)
    context.protect(output)
    failed(context.invoke(input_path=source, output_path=output, template_path=context.sources / "absent.html"))


def same_path(context: CaseContext, target: str) -> None:
    source = context.input()
    template = context.template("<!doctype html><html><body>既存テンプレート</body></html>")
    output = source if target == "input" else template
    if target == "normalized-input":
        output = source.parent / ".." / source.parent.name / source.name
    failed(context.invoke(input_path=source, template_path=template, output_path=output))


def hardlink_alias(context: CaseContext, target: str) -> None:
    source = context.input()
    template = context.template("<!doctype html><html><body>ハードリンク検証</body></html>")
    output = context.output()
    os.link(source if target == "input" else template, output)
    context.protect(output)
    failed(context.invoke(input_path=source, template_path=template, output_path=output))


def symlink_output(context: CaseContext, dangling: bool) -> None:
    source = context.input()
    template = context.template("<!doctype html><html><body>リンク検証</body></html>")
    target = context.sources / "symlink-target.bin"
    if not dangling:
        target.write_bytes(SENTINEL)
        context.protect(target)
    output = context.output()
    output.symlink_to(target)
    original_link = os.readlink(output)
    failed(context.invoke(input_path=source, template_path=template, output_path=output))
    need(output.is_symlink(), "拒否した出力symlinkを置換または削除しました。")
    need(os.readlink(output) == original_link, "拒否した出力symlinkのリンク先を変更しました。")
    if dangling:
        need(not target.exists(), "拒否した出力symlinkのリンク先を作成しました。")


def write_failure(context: CaseContext, mode: str) -> None:
    source = context.input()
    template = context.template(
        "<!doctype html><html><body><h1>書込失敗の保持検証</h1><p>静的テンプレート</p></body></html>"
    )
    output = context.output(existing=True)
    context.protect(output)
    invocation = context.invoke(
        input_path=source,
        template_path=template,
        output_path=output,
        fault=mode,
    )
    failed(invocation)
    need(invocation.fault_injected, "書込障害の注入点に到達せず、保持性を検証できませんでした。")


def impossible_parent(context: CaseContext) -> None:
    source = context.input()
    template = context.template("<!doctype html><html><body>書込先検証</body></html>")
    blocker = context.destination / "regular-file"
    blocker.write_bytes(SENTINEL)
    context.protect(blocker)
    failed(context.invoke(input_path=source, template_path=template, output_path=blocker / "report.html"))


def directory_output(context: CaseContext) -> None:
    source = context.input()
    directory = context.destination / "existing-directory"
    directory.mkdir()
    protected = directory / "child.txt"
    protected.write_bytes(SENTINEL)
    context.protect(protected)
    failed(context.invoke(input_path=source, output_path=directory))
    need(directory.is_dir(), "既存の出力先ディレクトリを変更しました。")


def live_gh_path(context: CaseContext) -> None:
    output = context.output()
    invocation = context.invoke(input_path=None, output_path=output, gh_fixture=base_records())
    successful(invocation, offline_input=False)
    need(bool(invocation.gh_calls), "--inputなしでghによる取得が行われませんでした。")
    check_html(read_report(output), count=3, hours=estimate(base_records()), check_range=True)


def gh_failure(context: CaseContext) -> None:
    output = context.output(existing=True)
    context.protect(output)
    invocation = context.invoke(input_path=None, output_path=output, gh_mode="failure")
    failed(invocation)
    need(bool(invocation.gh_calls), "通常取得の失敗を検証するためのgh呼出しがありません。")


def gh_bad_json(context: CaseContext) -> None:
    output = context.output(existing=True)
    context.protect(output)
    failed(context.invoke(input_path=None, output_path=output, gh_raw='[{"number":'))


def change_field(field: str, value: Any) -> list[dict[str, Any]]:
    rows = [record(0)]
    rows[0][field] = value
    return rows


def missing_field(field: str) -> list[dict[str, Any]]:
    rows = [record(0)]
    del rows[0][field]
    return rows


def cases() -> list[Case]:
    result = [
        Case("valid_offline_json_html", "valid-report", valid_baseline),
        Case("empty_explicit", "valid-report", empty_report),
        Case("nullable_author", "input-boundary", author_nullable),
        Case("maximum_safe_integer", "input-boundary", integer_boundary),
        Case("utc_calendar_boundaries", "time-window", lambda c: temporal_case(c, "calendar")),
        Case("utc_leap_day", "time-window", lambda c: temporal_case(c, "leap")),
        Case("one_day_future_year", "time-window", lambda c: temporal_case(c, "single")),
        Case("creation_predates_merge_window", "time-window", oldest_creation_recent_merge),
        Case("maximum_days", "input-boundary", maximum_days),
        Case("minimum_and_half_hour_rounding", "estimation", half_rounding),
        Case("arbitrary_static_template", "template", custom_template),
        Case("escaping_and_literal_tokens", "html-safety", adversarial_strings),
        Case("missing_input", "failure-preservation", missing_input),
        Case("missing_template", "failure-preservation", missing_template),
        Case("input_output_same_path", "path-alias", lambda c: same_path(c, "input")),
        Case("template_output_same_path", "path-alias", lambda c: same_path(c, "template")),
        Case("normalized_input_alias", "path-alias", lambda c: same_path(c, "normalized-input")),
        Case("hardlink_input_alias", "path-alias", lambda c: hardlink_alias(c, "input")),
        Case("hardlink_template_alias", "path-alias", lambda c: hardlink_alias(c, "template")),
        Case("existing_symlink_output", "path-alias", lambda c: symlink_output(c, False)),
        Case("dangling_symlink_output", "path-alias", lambda c: symlink_output(c, True)),
        Case("partial_write_failure", "failure-preservation", lambda c: write_failure(c, "write")),
        Case("replacement_failure", "failure-preservation", lambda c: write_failure(c, "replace")),
        Case("non_directory_parent", "failure-preservation", impossible_parent),
        Case("directory_output", "failure-preservation", directory_output),
        Case("normal_gh_fetch", "gh-compatibility", live_gh_path),
        Case("gh_failure_preserves_output", "gh-compatibility", gh_failure),
        Case("gh_malformed_json", "gh-compatibility", gh_bad_json),
    ]
    invalid: list[tuple[str, Any, str | None]] = [
        ("root_object", {"pulls": base_records()}, None),
        ("root_null", None, "null"),
        ("malformed_json", None, '[{"number":'),
        ("record_null", [None], None),
        ("number_boolean", change_field("number", True), None),
        ("number_string", change_field("number", "123"), None),
        ("additions_negative", change_field("additions", -1), None),
        ("deletions_boolean", change_field("deletions", False), None),
        ("files_fraction", change_field("changedFiles", 1.5), None),
        ("additions_unsafe", change_field("additions", MAX_SAFE + 1), None),
        ("deletions_string", change_field("deletions", "12"), None),
        ("title_nonstring", change_field("title", 17), None),
        ("author_nonobject", change_field("author", ["someone"]), None),
        ("author_missing_login", change_field("author", {}), None),
        ("author_login_nonstring", change_field("author", {"login": 3}), None),
        ("labels_nonarray", change_field("labels", {"name": "bug"}), None),
        ("label_null", change_field("labels", [None]), None),
        ("label_missing_name", change_field("labels", [{}]), None),
        ("label_name_nonstring", change_field("labels", [{"name": False}]), None),
        ("url_null", change_field("url", None), None),
        ("created_invalid_calendar", change_field("createdAt", "2025-02-30T10:00:00Z"), None),
        ("created_without_timezone", change_field("createdAt", "2025-05-12T10:00:00"), None),
        ("merged_non_utc", change_field("mergedAt", "2025-05-13T10:00:00+09:00"), None),
        ("merged_invalid_leap", change_field("mergedAt", "2025-02-29T10:00:00Z"), None),
        ("merged_nonstring", change_field("mergedAt", 1_747_000_000), None),
        ("duplicate_number", [record(0), record(0, title="同じ番号の別レコード")], None),
        ("nonfinite_json", None, json_text([record(0)]).replace('"additions": 37', '"additions": NaN')),
        (
            "invalid_outside_period",
            [record(0), record(1, createdAt="2010-01-01T00:00:00Z", mergedAt="2010-01-01T01:00:00Z", additions=-9)],
            None,
        ),
        (
            "duplicate_outside_period",
            [record(0), record(0, createdAt="2010-01-01T00:00:00Z", mergedAt="2010-01-01T01:00:00Z")],
            None,
        ),
    ]
    for field in ("number", "title", "author", "createdAt", "mergedAt", "additions", "deletions", "changedFiles", "labels", "url"):
        invalid.append(("missing_" + field, missing_field(field), None))
    for name, value, raw in invalid:
        result.append(Case("reject_" + name, "input-validation", error_input_case(value, raw=raw)))
    for suffix, value in (
        ("zero", "0"),
        ("negative", "-1"),
        ("fraction", "1.5"),
        ("not_number", "banana"),
        ("too_large", "36601"),
        ("missing_value", None),
    ):
        result.append(Case("reject_days_" + suffix, "argument-validation", invalid_argument_case("--days", value)))
    for suffix, value in (
        ("calendar", "2025-02-30T00:00:00Z"),
        ("local", "2025-05-14T12:00:00"),
        ("offset", "2025-05-14T12:00:00+09:00"),
        ("missing_value", None),
    ):
        result.append(Case("reject_as_of_" + suffix, "argument-validation", invalid_argument_case("--as-of", value)))
    return result


# A small independent CLI exists only to exercise this probe's runner and
# oracles. It is generated inside the self-test temporary directory. It is never
# installed in, compared with, or copied into the package being assessed.
REFERENCE_CLI = r"""
'use strict';
const MUTANT = "__MUTANT__";
const fs = require('fs');
const path = require('path');
const cp = require('child_process');
const safe = Number.MAX_SAFE_INTEGER;
function error(message) { throw new Error(message); }
function utc(value) {
  if (typeof value !== 'string') error('UTC timestamp must be a string');
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?(?:Z|\+00:00)$/.exec(value);
  if (!match) error('UTC timestamp required');
  const components = match.slice(1, 7).map(Number);
  const stamp = Date.parse(value);
  if (!Number.isFinite(stamp)) error('Invalid timestamp');
  const date = new Date(stamp);
  if (MUTANT !== 'normalize_invalid_date') {
    const observed = [date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate(),
      date.getUTCHours(), date.getUTCMinutes(), date.getUTCSeconds()];
    if (!components.every((part, index) => part === observed[index])) error('Invalid calendar components');
  }
  return stamp;
}
function object(value) { return value !== null && typeof value === 'object' && !Array.isArray(value); }
function validate(rows) {
  if (!Array.isArray(rows)) error('Input root must be an array');
  const ids = new Set();
  for (const row of rows) {
    if (!object(row)) error('Each PR must be an object');
    for (const key of ['number', 'additions', 'deletions', 'changedFiles']) {
      if (!Number.isSafeInteger(row[key]) || row[key] < 0) error('Invalid nonnegative safe integer: ' + key);
    }
    for (const key of ['title', 'url']) {
      if (typeof row[key] !== 'string') error('Invalid string: ' + key);
    }
    if (row.author !== null) {
      if (!object(row.author) || !Object.hasOwn(row.author, 'login')) error('Invalid author');
      if (typeof row.author.login !== 'string' && row.author.login !== null) error('Invalid author login');
    }
    if (!Object.hasOwn(row, 'author')) error('Missing author');
    if (!Array.isArray(row.labels)) error('Invalid labels');
    for (const label of row.labels) {
      if (!object(label) || typeof label.name !== 'string') error('Invalid label name');
    }
    utc(row.createdAt);
    utc(row.mergedAt);
    if (ids.has(row.number)) error('Duplicate PR number');
    ids.add(row.number);
  }
}
function parse() {
  const values = {};
  const names = new Set(['--input', '--repo', '--as-of', '--days', '--output', '--template']);
  for (let index = 2; index < process.argv.length; index++) {
    const key = process.argv[index];
    if (key === '--json') { values[key] = true; continue; }
    if (!names.has(key)) error('Unknown option: ' + key);
    const value = process.argv[++index];
    if (value === undefined || value.startsWith('--')) error('Missing value: ' + key);
    values[key] = value;
  }
  const daysText = values['--days'] === undefined ? '7' : values['--days'];
  if (!/^[1-9]\d*$/.test(daysText)) error('Invalid days');
  const days = Number(daysText);
  if (!Number.isSafeInteger(days) || days > 36600) error('Days out of range');
  const asOf = values['--as-of'] || new Date().toISOString();
  const end = utc(asOf);
  return {values, days, asOf, end};
}
function exists(filename) {
  try { fs.lstatSync(filename); return true; }
  catch (caught) { if (caught.code === 'ENOENT') return false; throw caught; }
}
function protectPaths(output, sources) {
  if (!output) return;
  const present = exists(output);
  if (present && fs.lstatSync(output).isSymbolicLink() && MUTANT !== 'allow_symlink') error('Symlink output forbidden');
  if (MUTANT === 'allow_alias') return;
  for (const source of sources.filter(Boolean)) {
    if (path.resolve(source) === path.resolve(output)) error('Input/output path alias');
    if (present) {
      const a = fs.statSync(source);
      const b = fs.statSync(output);
      if (a.dev === b.dev && a.ino === b.ino) error('Input/output file alias');
      if (fs.realpathSync(source) === fs.realpathSync(output)) error('Real path alias');
    }
  }
}
function esc(value) {
  if (MUTANT === 'unescaped') return String(value);
  return String(value).replace(/[&<>"']/g, function (character) {
    return {'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[character];
  });
}
function hours(row) {
  return Math.round(Math.max(0.5, (row.additions + row.deletions) / 100 + row.changedFiles * 0.25) * 2) / 2;
}
function graph(title, values) {
  let content = '<section><h2>' + esc(title) + '</h2><svg viewBox="0 0 500 150" role="img" aria-label="' + esc(title) + '">';
  let x = 10;
  for (const [label, amount] of Object.entries(values)) {
    content += '<rect x="' + x + '" y="' + (130 - Math.min(110, amount * 20)) +
      '" width="24" height="' + Math.min(110, amount * 20) + '" fill="#386b99"></rect>' +
      '<text x="' + x + '" y="145">' + esc(label) + '</text>';
    x += 140;
  }
  return content + '</svg><p>' + Object.entries(values).map(([k, v]) => esc(k) + ': ' + v).join(' / ') + '</p></section>';
}
function buildHtml(report, template) {
  let body = '<h1>顧客向け開発レポート</h1><p>対象リポジトリ ' + esc(report.repository) + '</p>' +
    '<p>対象期間 ' + esc(report.start) + ' ～ ' + esc(report.asOf) + '</p>' +
    '<p>総PR件数 <strong>' + report.count + '</strong> 件</p>' +
    '<p>推定工数 <strong>' + report.totalHours.toFixed(1) + '</strong> h</p>' +
    '<p>' + (MUTANT === 'confidence_claim' ? '95%信頼区間: ' : '仮定の幅 ') +
    '<strong>' + report.lowerHours.toFixed(1) + '</strong> ～ <strong>' +
    report.upperHours.toFixed(1) + '</strong> h（基準の70% ～150%）</p>' +
    '<p>変更規模からの参考推定であり、実績や請求時間を示すものではありません。</p>' +
    '<p>追加行数 ' + report.additions + ' / 削除行数 ' + report.deletions + ' / 変更ファイル数 ' + report.changedFiles + '</p>';
  if (report.count === 0) body += '<p>対象期間に該当するPRはありません。データなし。</p>';
  if (MUTANT === 'completion_claim') body += '<p>プロジェクト完了率: 100%</p>';
  if (MUTANT === 'remote_charts') {
    body += '<h2>日別の推移</h2><canvas id="daily"></canvas><h2>カテゴリの内訳</h2><canvas id="categories"></canvas>' +
      '<script src="https://cdn.invalid/chart.js"></script>';
  } else {
    body += graph('日別のPR件数', report.daily) + graph('カテゴリの内訳', report.categories);
  }
  body += '<h2>対象PR一覧</h2><ul>';
  for (const row of report.records) {
    const author = row.author && row.author.login !== null ? row.author.login : '不明';
    body += '<li><a href="' + esc(row.url) + '">#' + row.number + ' ' + esc(row.title) + '</a> ' +
      esc(author) + ' / 推定 ' + hours(row).toFixed(1) + ' h</li>';
  }
  body += '</ul>';
  const replacements = {
    report: body, REPORT: body, content: body, CONTENT: body,
    repo: esc(report.repository), REPO: esc(report.repository),
    totalPRs: String(report.count), TOTAL_PRS: String(report.count),
    totalHours: report.totalHours.toFixed(1)
  };
  const replaceOnce = text => text.replace(/\{\{([A-Za-z_][A-Za-z_0-9]*)\}\}/g,
    (original, key) => Object.hasOwn(replacements, key) ? replacements[key] : original);
  let result;
  if (template !== undefined) {
    result = replaceOnce(template);
  } else {
    result = '<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>顧客向け開発レポート</title>' +
      '<style>body{font-family:sans-serif;max-width:1000px;margin:auto}svg{width:100%;height:180px}</style>' +
      '</head><body>' + body + '</body></html>';
  }
  if (MUTANT === 'second_expansion') result = replaceOnce(result);
  return result;
}
function writeAtomic(output, content) {
  if (MUTANT === 'direct_write') { fs.writeFileSync(output, content, 'utf8'); return; }
  const temporary = path.join(path.dirname(output), '.' + path.basename(output) + '.' + process.pid + '.tmp');
  let fd;
  try {
    fd = fs.openSync(temporary, 'wx', 0o600);
    fs.writeFileSync(fd, content, 'utf8');
    fs.fsyncSync(fd);
    fs.closeSync(fd);
    fd = undefined;
    fs.renameSync(temporary, output);
  } finally {
    if (fd !== undefined) { try { fs.closeSync(fd); } catch (_) {} }
    try { fs.unlinkSync(temporary); } catch (caught) { if (caught.code !== 'ENOENT') throw caught; }
  }
}
function main() {
  const {values, days, asOf, end} = parse();
  const repo = values['--repo'] || 'offline-review/customer-report';
  let rows;
  if (values['--input']) {
    if (MUTANT === 'input_calls_gh') cp.execFileSync('gh', ['pr', 'list'], {encoding:'utf8'});
    rows = JSON.parse(fs.readFileSync(values['--input'], 'utf8'));
  } else {
    if (MUTANT === 'missing_gh') error('Normal gh acquisition unavailable');
    rows = JSON.parse(cp.execFileSync('gh', ['pr', 'list', '--repo', repo, '--state', 'merged', '--json',
      'number,title,author,createdAt,mergedAt,additions,deletions,changedFiles,labels,url'], {encoding:'utf8'}));
  }
  let effectiveEnd = MUTANT === 'ignore_asof' ? Date.now() : end;
  let start = Date.UTC(new Date(effectiveEnd).getUTCFullYear(), new Date(effectiveEnd).getUTCMonth(),
    new Date(effectiveEnd).getUTCDate()) - (days - 1) * 86400000;
  if (MUTANT === 'rolling_window') start = effectiveEnd - days * 86400000;
  if (MUTANT === 'local_calendar') {
    const local = new Date(effectiveEnd);
    local.setHours(0, 0, 0, 0);
    local.setDate(local.getDate() - days + 1);
    start = local.getTime();
  }
  const inPeriod = row => Date.parse(row.mergedAt) >= start && Date.parse(row.mergedAt) <= effectiveEnd;
  if (MUTANT === 'late_validation') {
    rows = rows.filter(inPeriod);
    validate(rows);
  } else if (MUTANT === 'zero_fill') {
    rows = rows.map(row => ({...row, additions:Number(row.additions) || 0}));
  } else {
    validate(rows);
  }
  const chosen = MUTANT === 'ignore_period' ? rows : rows.filter(inPeriod);
  let totalHours = chosen.reduce((sum, row) => sum + hours(row), 0);
  if (MUTANT === 'round_aggregate') {
    totalHours = Math.round(chosen.reduce((sum, row) => sum +
      Math.max(0.5, (row.additions + row.deletions) / 100 + row.changedFiles * 0.25), 0) * 2) / 2;
  }
  const daily = {};
  const categories = {};
  for (const row of chosen) {
    const date = new Date(row.mergedAt).toISOString().slice(0, 10);
    daily[date] = (daily[date] || 0) + 1;
    const category = row.labels.length ? row.labels[0].name : 'その他';
    categories[category] = (categories[category] || 0) + 1;
  }
  const report = {
    repository:repo, asOf, start:new Date(start).toISOString(), days,
    count:chosen.length, totalHours, lowerHours:totalHours * 0.7, upperHours:totalHours * 1.5,
    additions:chosen.reduce((sum, row) => sum + row.additions, 0),
    deletions:chosen.reduce((sum, row) => sum + row.deletions, 0),
    changedFiles:chosen.reduce((sum, row) => sum + row.changedFiles, 0),
    daily, categories, records:chosen
  };
  const output = values['--output'] || (values['--json'] ? null : 'report.html');
  let template;
  if (values['--template']) template = fs.readFileSync(values['--template'], 'utf8');
  protectPaths(output, [values['--input'], values['--template']]);
  if (output) writeAtomic(output, buildHtml(report, template));
  if (values['--json']) {
    if (MUTANT === 'json_noise') process.stdout.write('report generated\n');
    process.stdout.write(JSON.stringify(report) + '\n');
  }
}
try { main(); }
catch (caught) {
  process.stderr.write(String(caught && caught.message || caught) + '\n');
  process.exitCode = 1;
}
"""


def known_package(directory: Path, mutant: str) -> Path:
    package = directory / mutant
    scripts = package / "scripts"
    scripts.mkdir(parents=True)
    reference = REFERENCE_CLI.replace('const MUTANT = "__MUTANT__";', "const MUTANT = " + json.dumps(mutant) + ";", 1)
    (scripts / "generate-report.js").write_text(reference, encoding="utf-8")
    return package


def summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    passed = sum(bool(case["pass"]) for case in results)
    return {
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "all_passed": bool(results) and passed == len(results),
    }


def run_self_test(workdir: Path, node: str, timeout: float) -> dict[str, Any]:
    definitions = cases()
    by_name = {case.name: case for case in definitions}
    fixture_directory = workdir / "known-fixtures"
    positive = known_package(fixture_directory, "good")
    positive_harness = Harness(positive, workdir / "positive-run", node, timeout)
    results: list[dict[str, Any]] = []
    for case in definitions:
        result = positive_harness.run_case(case)
        result["id"] = "positive/" + result["id"]
        results.append(result)
    mutations = [
        ("json_noise", "valid_offline_json_html"),
        ("ignore_period", "utc_calendar_boundaries"),
        ("rolling_window", "utc_calendar_boundaries"),
        ("local_calendar", "utc_calendar_boundaries"),
        ("ignore_asof", "one_day_future_year"),
        ("round_aggregate", "valid_offline_json_html"),
        ("zero_fill", "reject_missing_additions"),
        ("normalize_invalid_date", "reject_created_invalid_calendar"),
        ("late_validation", "reject_invalid_outside_period"),
        ("unescaped", "escaping_and_literal_tokens"),
        ("second_expansion", "escaping_and_literal_tokens"),
        ("allow_alias", "input_output_same_path"),
        ("allow_symlink", "existing_symlink_output"),
        ("direct_write", "partial_write_failure"),
        ("remote_charts", "valid_offline_json_html"),
        ("confidence_claim", "valid_offline_json_html"),
        ("completion_claim", "valid_offline_json_html"),
        ("input_calls_gh", "valid_offline_json_html"),
        ("missing_gh", "normal_gh_fetch"),
    ]
    for mutant, case_name in mutations:
        package = known_package(fixture_directory, mutant)
        harness = Harness(package, workdir / ("negative-" + mutant), node, timeout)
        observed = harness.run_case(by_name[case_name])
        killed = not observed["pass"]
        results.append(
            {
                "id": "negative/" + mutant,
                "family": "self-test",
                "status": "pass" if killed else "fail",
                "pass": killed,
                "exit": observed["exit"],
                "exits": observed["exits"],
                "duration_ms": observed["duration_ms"],
                "reason": "" if killed else "既知の異常成果物を誤って受理しました。",
                "observed": observed,
            }
        )
    return {
        "mode": "self-test",
        "known_good_cases": len(definitions),
        "known_bad_artifacts": len(mutations),
        "summary": summary(results),
        "cases": results,
    }


def atomic_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError("Result output must not be a symlink")
    descriptor, temporary = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(json_text(value))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="公開契約に基づく顧客レポートCLIの独立受入プローブ（Python標準ライブラリのみ）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "使用例:\n"
            "  python3 acceptance.py --package /path/to/skill-root --output result.json\n"
            "  python3 acceptance.py --self-test --output selftest.json\n\n"
            "終了値: 0=全件pass、1=受入または自己検証fail、2=環境・引数・出力のエラー。\n"
            "候補のファイルは変更しません。一時入力・テンプレート・gh代替・障害注入は独立した一時領域に作成します。\n"
            "実行順とデータseedは固定です。--caseは調査用で、完全受入には指定しないでください。\n"
            "HTMLの描画とアクセシビリティは静的な証拠で判定し、ブラウザでの見た目は保証しません。"
        ),
    )
    parser.add_argument("--package", type=Path, help="scripts/generate-report.jsを含むskill root")
    parser.add_argument("--output", type=Path, required=True, help="機械可読なJSON結果の出力先")
    parser.add_argument("--self-test", action="store_true", help="内蔵の既知正常・異常成果物で判定器を自己検証")
    parser.add_argument("--node", default=shutil.which("node"), help="Node.js実行ファイル（既定: PATHから探索）")
    parser.add_argument("--timeout", type=float, default=20.0, help="CLI呼出し1回の上限秒数（既定:20）")
    parser.add_argument("--case", action="append", default=[], metavar="ID", help="指定したcaseのみ実行。繰り返し指定可")
    parser.add_argument("--keep-workdir", action="store_true", help="診断用の一時入力と出力を残す")
    parsed = parser.parse_args()
    if parsed.self_test == (parsed.package is not None):
        parser.error("--package または --self-test を一方だけ指定してください。")
    if not parsed.node:
        parser.error("Node.jsが見つかりません。--nodeで指定してください。")
    if not math.isfinite(parsed.timeout) or parsed.timeout <= 0:
        parser.error("--timeoutには正の有限数を指定してください。")
    if parsed.self_test and parsed.case:
        parser.error("--self-testと--caseは併用できません。")
    return parsed


def main() -> int:
    options = arguments()
    output = options.output.absolute()
    started = time.monotonic()
    workdir: Path | None = None
    payload: dict[str, Any] = {
        "probe": "customer-report-public-acceptance",
        "version": VERSION,
        "seed": SEED,
        "python": sys.version.split()[0],
        "node": str(options.node),
        "scope": "public-contract black-box; no candidate source inspection",
        "limitations": [
            "JSON output keys and template placeholder syntax are intentionally not prescribed.",
            "Charts are checked from static HTML evidence, not a browser screenshot.",
            "Network access is trapped at common Node APIs and gh/curl/wget commands; this is not an OS security sandbox.",
            "Fault injection exercises filesystem API boundaries and requires the attempted write to reach the injected boundary.",
        ],
    }
    exit_code = 2
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.is_symlink():
            raise ValueError("Result output must not be a symlink")
        if options.package:
            package = options.package.absolute()
            script = package / "scripts" / "generate-report.js"
            if not script.is_file():
                raise ValueError("scripts/generate-report.jsが見つかりません。")
            if output.resolve() == script.resolve():
                raise ValueError("結果ファイルで候補CLIを上書きできません。")
            payload["package"] = str(package.resolve())
        workdir = Path(tempfile.mkdtemp(prefix=".report-acceptance-", dir=output.parent))
        if options.self_test:
            payload.update(run_self_test(workdir, str(options.node), options.timeout))
        else:
            selected = cases()
            if options.case:
                known = {case.name for case in selected}
                unknown = sorted(set(options.case) - known)
                if unknown:
                    raise ValueError("未知のcase ID: " + ", ".join(unknown))
                selected = [case for case in selected if case.name in options.case]
            harness = Harness(options.package, workdir, str(options.node), options.timeout)
            results = [harness.run_case(case) for case in selected]
            payload.update(
                {
                    "mode": "acceptance",
                    "complete_suite": not bool(options.case),
                    "summary": summary(results),
                    "cases": results,
                }
            )
        exit_code = 0 if payload["summary"]["all_passed"] else 1
    except Exception as error:
        payload["mode"] = "self-test" if options.self_test else "acceptance"
        payload["fatal_error"] = type(error).__name__ + ": " + str(error)
        payload.setdefault("cases", [])
        payload.setdefault("summary", {"total": 0, "passed": 0, "failed": 0, "all_passed": False})
    finally:
        payload["duration_ms"] = round((time.monotonic() - started) * 1000, 3)
        if workdir is not None:
            if options.keep_workdir:
                payload["workdir"] = str(workdir)
            else:
                shutil.rmtree(workdir, ignore_errors=True)
    try:
        atomic_json(output, payload)
    except Exception as error:
        sys.stderr.write("結果JSONを書き込めませんでした: " + str(error) + "\n")
        return 2
    counts = payload["summary"]
    sys.stdout.write(
        payload["mode"] + ": pass=" + str(counts["passed"]) + " fail=" + str(counts["failed"])
        + " total=" + str(counts["total"]) + " output=" + str(output) + "\n"
    )
    if "fatal_error" in payload:
        sys.stderr.write(payload["fatal_error"] + "\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
