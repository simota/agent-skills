# Changelog Best Practices

Purpose: Use this reference when Launch must produce release notes or changelog entries that are readable, category-accurate, and audience-fit.

Structure follows Keep a Changelog 1.1.0 (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`; latest first, ISO dates); commit syntax follows Conventional Commits 1.0.0.

## Conventional Commits Mapping

| Commit type | Changelog category | SemVer hint |
|-------------|-------------------|-------------|
| `feat` | `Added` | Minor |
| `fix` | `Fixed` | Patch |
| `feat!` / `BREAKING CHANGE` | `Changed` + breaking note | Major |
| `perf` | `Changed` | Patch |
| `security` | `Security` | Patch |
| `deprecate` | `Deprecated` | N/A |

Internal-only types (`refactor`, `docs`, `test`, `chore`, `ci`, `build`, `style`) are usually omitted unless they change user-facing behavior.

## Audience Split

| Audience | Focus |
|----------|-------|
| Customer-facing | User impact, business language, minimal technical detail |
| Developer-facing | PR numbers, technical specificity, implementation detail |

## Anti-Patterns

| ID | Anti-pattern | Guardrail |
|----|--------------|-----------|
| `CL-01` | Copy-pasting `git log` | Curate from PR titles and verified summaries |
| `CL-02` | Missing major changes | Review all merged PRs in scope |
| `CL-03` | Missing deprecations | Always emit `Deprecated` when relevant |
| `CL-04` | Inconsistent date format | Use ISO `YYYY-MM-DD` |
| `CL-05` | No version number | Pair version and date |
| `CL-06` | Everything marked `Fixed` | Use the category system correctly |
| `CL-07` | Internal noise in user notes | Filter to user-visible impact |
| `CL-08` | Breaking changes buried | Put them at the top or in a dedicated section |

## Launch Quality Gates

- If all entries fall into one category, verify classification.
- If breaking changes exist, highlight them explicitly.
- If the report is customer-facing, rewrite implementation detail into user-facing impact language.

## Automation Toolchain

| Tool | When to recommend |
|------|-------------------|
| `semantic-release` | Mature single-package repos with strict commit hygiene |
| `release-please` | Teams that want a human checkpoint (Release PR) before publish |
| `changesets` | Monorepos with independent package versioning |
| `git-cliff` | Self-hosted CI without a Node toolchain |

When recommending a tool, capture commit-style adherence, monorepo posture, and whether the team prefers automation or PR-based human review.
