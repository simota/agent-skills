# Dependency Upgrade Anti-Patterns

> Failure patterns in npm/Node.js dependency upgrades, version-management traps, and best practices for update strategy

## 1. The 7 Major Dependency Upgrade Anti-Patterns

| # | Anti-Pattern | Problem | Symptoms | Countermeasure |
|---|-------------|------|------|------|
| **DU-01** | **All-at-Once** | Updating multiple major versions simultaneously | Unresolvable dependency conflicts, undebuggable failures | Batch patch/minor updates together; commit each major update individually |
| **DU-02** | **Changelog Skip** | Bumping versions without checking Breaking Changes | Integration failures, unexpected API changes, runtime errors | Always review the "Breaking Changes" section of GitHub Releases |
| **DU-03** | **Version Drift** | A large gap accumulates from going long periods without updating | Latest libraries don't run on Node 16, an "Upgrade Cliff" forms | Regular small updates; use Renovate/Dependabot |
| **DU-04** | **Legacy Peer Deps Abuse** | Ignoring peer dependency conflicts with `--legacy-peer-deps` | Runtime errors, unexpected behavior, root causes left unaddressed | Use only as a temporary workaround; prioritize a proper fix |
| **DU-05** | **Binary Breakage Blindness** | Ignoring native module breakage on a Node major version change | Image-processing/crypto tools misbehave, build failures | Remove node_modules + lockfile → reinstall, verify C++ addons |
| **DU-06** | **Manual Version Editing** | Manually rewriting version numbers in package.json | Typos, inconsistency with the lockfile, wrong version ranges | Use an interactive tool such as `pnpm update -i` / `npx ncu -i` |
| **DU-07** | **Ambiguous Versioning** | Allowing wide version ranges with `^` or `*` | Different versions installed across environments, unreproducible bugs | Commit the lockfile; pin versions strictly for production |

---

## 2. Update Strategy

1. Batch patch/minor updates → tests → one commit.
2. One major per commit, after reading its breaking changes.
3. Replacing a deprecated package is a separate ticket, never part of a maintenance PR.
4. Runtime upgrade last: target an LTS line, declare `engines`, verify native modules.

A minor bump can still break: SemVer is a promise, not a guarantee. CI installs from the committed lockfile (`npm ci` / `--frozen-lockfile`).

---

## 5. Integration with `detect`

```
Usage within `detect`:
  1. Screen for DU-01 through DU-07 during the ASSESS phase
  2. Run regular audits in coordination with dependency-health-scan.md
  3. Apply the staged update strategy during the PREPARE phase
  4. Submit the update report during the COMPLETE phase

Quality gates:
  - Batch major update → split into individual updates (prevents DU-01)
  - Changelog not reviewed → Breaking Changes review required (prevents DU-02)
  - Long unupdated → set a regular update cycle (prevents DU-03)
  - `--legacy-peer-deps` used → a root-cause fix plan is required (prevents DU-04)
  - Node version change → native module verification (prevents DU-05)
  - Lockfile not committed → committing must be enforced (prevents DU-07)
```
