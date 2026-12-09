"""Owned corpus boundaries shared by repository checkers.

Symlinked skill roots belong to another repository; real copied directories
cannot be identified as external by this predicate.
Lifecycle: failure=inconsistent ownership/counts; effect=one boundary predicate;
owner=gauge; removal=no external skill set linked into the checkout.
"""

from __future__ import annotations

import pathlib

#: Directories that never hold an auditable skill, regardless of contents.
INFRA_DIRS = frozenset({
    ".git", "node_modules", ".agents", ".archive",
    "_common", "_loops", "_prompts", "_templates",
})

#: Skills no longer in the tree. Mostly packages deleted from `.archive/` in
#: commit 7969059 (CHANGELOG "Removed — retired skill packages"). With the
#: directory gone this is the only record of their names short of git history,
#: which a shallow CI checkout does not have. A future sunset keeps its package
#: under `.archive/` and is read from there.
REMOVED_SKILLS = frozenset({
    "accord", "anvil", "bazaar", "bond", "clause", "crest", "cull", "director",
    "grok", "harvest", "hearth", "helm", "latch", "loom", "mint", "morph", "nest",
    "oath", "pipe", "plea", "relay", "riff", "sage", "shard", "sketch", "snap",
    "summon", "tempo", "titan", "trawl", "zine",
    # Retired without an archived package: absorbed in CHANGELOG prose
    # (`dock`, `wield`), renamed then retired (`agora`), or never archived
    # (`dawn`, `hex`, `sonar`, `realm`, `haul`).
    "dock", "wield", "agora", "dawn", "hex", "sonar", "realm", "haul",
})


def is_external(entry: pathlib.Path) -> bool:
    """True when `entry` is a skill directory owned by another repository.

    The signal is the symlink: this repo's own skills are real directories,
    and linked-in skill sets are `.gitignore`d precisely because they are not
    ours to version. Verified against `git check-ignore` at the time of writing.
    """
    return entry.is_symlink()


def is_skill_dir(entry: pathlib.Path, *, include_external: bool = False) -> bool:
    """True when `entry` is a skill directory this repository should audit."""
    if not entry.is_dir() or entry.name.startswith(".") or entry.name in INFRA_DIRS:
        return False
    if not (entry / "SKILL.md").is_file():
        return False
    return include_external or not is_external(entry)


def iter_skill_dirs(root: pathlib.Path, *, include_external: bool = False):
    """Yield the skill directories under `root`, sorted by name."""
    for entry in sorted(root.iterdir()):
        if is_skill_dir(entry, include_external=include_external):
            yield entry


def external_skill_dirs(root: pathlib.Path) -> list[pathlib.Path]:
    """The linked-in skill sets under `root` — reported, never audited."""
    return [
        entry
        for entry in sorted(root.iterdir())
        if is_external(entry) and is_skill_dir(entry, include_external=True)
    ]


def is_excluded_path(
    entry: pathlib.Path, root: pathlib.Path,
    excluded: frozenset[str] = frozenset({".git", ".agents", ".archive", "node_modules"}),
) -> bool:
    """True when `entry` sits under a directory that never holds live corpus content.

    `INFRA_DIRS` answers "is this a skill directory"; this answers "does anything
    here count as reachable at runtime". `.archive/` is the case that motivated it:
    a retired skill is on disk, is not installed, and resolving a live reference
    against it turns a dead link into a passing check.
    """
    # A link under an excluded directory stays excluded even if its target is
    # live. Conversely a live-looking alias cannot make an archived target live.
    candidates = [(entry.absolute(), root.absolute())]
    try:
        candidates.append((entry.resolve(), root.resolve()))
    except (OSError, RuntimeError):
        pass
    for candidate, base in candidates:
        try:
            parts = candidate.relative_to(base).parts
        except ValueError:
            continue
        if any(part in excluded for part in parts):
            return True
    return False


def is_archived_path(entry: pathlib.Path, root: pathlib.Path) -> bool:
    """True when `entry` is under `.archive/`: on disk, but a retired skill.

    Narrower than `is_excluded_path` for checks that read tracked files a reader
    can open: the `.agents/skills/` mirror is live content there, not an exclusion.
    """
    return is_excluded_path(entry, root, frozenset({".archive"}))
