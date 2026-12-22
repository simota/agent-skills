#!/usr/bin/env python3
"""
Refuse credentials in the corpus.

  CR-1  no file holds a string in a provider's live-credential format
  CR-2  no agent or cloud login file (`auth.json`, `.credentials.json`, ...) is in the tree
  CR-3  no file or directory was left unscanned because it cannot be read

Exit codes: 0 clean, 1 findings under `--severity error`.

Complexity Budget (`_common/HARNESS_DEBT.md` 3b):
  failure  -- F3: a pasted key or login file enters a public repository
  effect   -- the listed formats and file names block a commit. Does NOT find a
              password or a key whose format carries no prefix
  owner    -- sentinel
  removal  -- delete when the host's push protection covers the same formats on this repository
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SKIPPED_DIRS = {".git", ".venv", "node_modules", "__pycache__"}
LOGIN_FILES = {"auth.json", ".credentials.json", "credentials.json", "oauth_creds.json", ".netrc", "id_rsa", "id_ed25519"}
CREDENTIAL = re.compile(
    rb"\bAKIA(?!IOSFODNN7EXAMPLE)[0-9A-Z]{16}\b"
    rb"|\bgh[pousr]_[A-Za-z0-9]{36}\b"
    rb"|\bgithub_pat_[A-Za-z0-9_]{60,}"
    rb"|\bsk-ant-[A-Za-z0-9]+-[A-Za-z0-9_-]{40,}"
    rb"|\bxox[abp]-[0-9]{8,}-[0-9A-Za-z-]{20,}"
    rb"|\bAIza[0-9A-Za-z_-]{35}\b"
    rb"|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----\s+[A-Za-z0-9+/=]{40,}"
)


def findings(root: Path) -> list[str]:
    found = []

    def report_unread(path: Path, error: OSError) -> None:
        found.append(f"CR-3: {path.relative_to(root)} was not scanned, "
                     f"{error.__class__.__name__}: {error.strerror}")

    for directory, names, files in os.walk(
            root, onerror=lambda error: report_unread(Path(error.filename), error)):
        names[:] = [n for n in names if n not in SKIPPED_DIRS and not (Path(directory) / n).is_symlink()]
        for name in files:
            path = Path(directory) / name
            relative = path.relative_to(root)
            if name in LOGIN_FILES:
                found.append(f"CR-2: {relative} is a login file")
                continue
            try:
                if path.is_symlink():
                    continue
                data = path.read_bytes()
            except OSError as error:
                report_unread(path, error)
                continue
            match = CREDENTIAL.search(data)
            if match:
                line = data.count(b"\n", 0, match.start()) + 1
                found.append(f"CR-1: {relative}:{line} holds a credential-format string")
    return sorted(found)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--severity", choices=["warning", "error"], default="warning")
    args = parser.parse_args()
    found = findings(REPO_ROOT)
    for finding in found:
        print(f"[P0] {finding}")
    if not found:
        print("lint-credentials: OK")
    return 1 if found and args.severity == "error" else 0


if __name__ == "__main__":
    sys.exit(main())
