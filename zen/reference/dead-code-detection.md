# Dead Code Detection Delta

Purpose: Use this file before deleting code that might be unused, exported, dynamic, or protected by feature flags. Linter and compiler flags for unused symbols are model-known; use the repository's configured tools first.

## Tool Choice

| Ecosystem | Use | Trap |
|-----------|-----|------|
| TypeScript/JavaScript | `npx knip` (files, exports, types, dependencies) | `depcheck` was archived 2025-06-16; migrate to `knip` ([comparison & migration](https://knip.dev/explanations/comparison-and-migration)). `ts-prune` covers exports only, and its npm release (0.10.3) dates from 2021 although the repository is active again. `knip --fix` edits the tree: run report-only first. `--no-exit-code` keeps CI green during cleanup |
| Python | `vulture src/`, plus the repo's linter for unused imports | `vulture` cannot see dynamic access |
| Go | `deadcode -test ./...` (`golang.org/x/tools/cmd/deadcode`) | Without `-test`, test-only helpers are reported as dead |
| Rust | compiler `dead_code` warnings, `cargo-udeps` | Exported crate API is never reported |

## Dead Code Categories

| Category | Safe to Remove? |
|----------|-----------------|
| Unused local variable, import, private method | Yes |
| Commented-out code, debug logging in production | Yes |
| Unused exported function | Check external usage |
| Unused public API | May be called dynamically |
| Feature flag dead branch | Confirm flag is permanent |

## Safe Removal Checklist

Before removing code that appears dead:

- [ ] Search for string references (dynamic invocation)
- [ ] Check for reflection/metaprogramming usage
- [ ] Verify not used in tests only
- [ ] Check for external package consumers (if library)
- [ ] Confirm feature flags are truly retired
- [ ] Run full test suite after removal
