#!/usr/bin/env python3
"""
Lint commit messages and PR titles against `_common/GIT_GUIDELINES.md`.

  GC-1  subject is `<type>(<scope>)?: <description>` with a listed type
  GC-2  subject is at most 50 characters; GitHub's squash suffix ` (#123)` is not counted
  GC-3  no session/tool metadata line, and no co-author naming an AI tool
  GC-4  the description does not open with a skill's display name as the actor
        (`feat: Builder implements ...`); a skill in the scope is the subject, not the actor

Usage:
  lint-commits.py --message FILE          # commit-msg hook
  lint-commits.py --range BASE..HEAD      # CI; merge commits are skipped
  lint-commits.py --subject TEXT          # CI; PR title

Exit codes: 0 clean, 1 findings, 2 the input could not be read.

Complexity Budget (`_common/HARNESS_DEBT.md` 3b):
  failure  -- F3: the convention was prose only, and session trailers and
              over-long subjects reached main
  effect   -- the four rules block a commit and a PR. Does NOT judge whether the
              body explains why
  owner    -- guardian
  removal  -- delete when the host enforces the same rules on every branch
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import _corpus

REPO_ROOT = Path(__file__).resolve().parents[2]
TYPES = ("feat", "fix", "docs", "style", "refactor", "perf", "test", "chore", "ci", "security")
MAX_SUBJECT = 50

SUBJECT = re.compile(rf"(?:{'|'.join(TYPES)})(?:\([^()\s][^()]*\))?!?: (?P<description>\S.*)")
SQUASH_SUFFIX = re.compile(r" \(#\d+\)$")
AI_TOOL = r"claude|anthropic|codex|openai|chatgpt|copilot|cursor|gemini|antigravity|devin"
METADATA = re.compile(
    rf"^\W*(?:claude-session:|[\w-]*session[\w-]*:\s*https?://|generated (?:with|by)\b.*(?:{AI_TOOL})"
    rf"|co-authored-by:.*(?:{AI_TOOL}))|https://claude\.ai/code/session_",
    re.I,
)
GENERATED_SUBJECT = re.compile(r"(?:Merge |Revert \"|fixup! |squash! |amend! )")


def display_names() -> set[str]:
    roots = (REPO_ROOT, REPO_ROOT / ".claude" / "skills")
    return {d.name.capitalize() for root in roots if root.is_dir() for d in _corpus.iter_skill_dirs(root)}


def check_subject(subject: str, names: set[str]) -> list[str]:
    if GENERATED_SUBJECT.match(subject):
        return []
    subject = SQUASH_SUFFIX.sub("", subject)
    findings = []
    match = SUBJECT.fullmatch(subject)
    if match is None:
        findings.append(f"GC-1: `{subject}` is not `<type>(<scope>): <description>` with type {'/'.join(TYPES)}")
    if len(subject) > MAX_SUBJECT:
        findings.append(f"GC-2: subject is {len(subject)} characters, limit {MAX_SUBJECT}: `{subject}`")
    if match and match["description"].split()[0].rstrip(":,") in names:
        findings.append(f"GC-4: `{match['description'].split()[0]}` is the actor of `{subject}`; name the change")
    return findings


def check_message(message: str, names: set[str]) -> list[str]:
    lines = message.strip("\n").split("\n")
    findings = check_subject(lines[0], names)
    findings += [f"GC-3: remove tool metadata line `{line.strip()}`" for line in lines if METADATA.search(line)]
    return findings


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO_ROOT, check=True, capture_output=True, text=True).stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--message", type=Path)
    source.add_argument("--range")
    source.add_argument("--subject")
    args = parser.parse_args()

    names = display_names()
    try:
        if args.subject is not None:
            findings = check_subject(args.subject, names)
        elif args.message is not None:
            cleaned = subprocess.run(
                ["git", "stripspace", "--strip-comments"], check=True, capture_output=True, text=True,
                input=args.message.read_text(encoding="utf-8").split("\n# ------------------------ >8", 1)[0],
            ).stdout
            findings = check_message(cleaned, names) if cleaned else []
        else:
            findings = [
                f"{sha[:8]} {finding}"
                for sha in git("rev-list", "--no-merges", args.range, "--").split()
                for finding in check_message(git("log", "-1", "--format=%B", sha), names)
            ]
    except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
        print(f"lint-commits: cannot read input: {getattr(error, 'stderr', None) or error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
