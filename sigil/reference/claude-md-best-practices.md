# CLAUDE.md Best Practices

Purpose: load this when Sigil generates, updates, or reconciles project guidance that overlaps with `CLAUDE.md`.

## Contents

1. Maturity model
2. What to exclude
3. RFC 2119 wording
4. `@path` imports
5. Hierarchical precedence

## Maturity Model (`L0-L6`)

| Level | Name | Typical state |
|-------|------|---------------|
| `L0` | Absent | no `CLAUDE.md` |
| `L1` | Minimal | language and style rules only |
| `L2` | Structured | clear sections for tests, git, tooling |
| `L3` | Comprehensive | architecture, security, CI/CD guidance |
| `L4` | Composable | shared sections behind `@path` imports (dedup + ownership, not a context saving) |
| `L5` | Adaptive | conditional rules by environment or branch |
| `L6` | Self-Evolving | hooks and CI keep rules updated |

### Recommended Path

```text
L0 -> L1 -> L2 -> L3 -> L4 -> L5 -> L6
```

Split with `@path` imports when multiple teams own different sections. Avoid splitting when the file is under `100` lines.

> **Splitting is deduplication and ownership, not a size fix.** `@path` imports resolve when
> CLAUDE.md loads, so the imported bytes count toward the same budget — the ceiling applies to the
> **resolved total**: ≤ 200 lines recommended, ≤ 300 absolute (`hone/reference/key-thresholds.md`
> § Instruction file sizing, the canonical thresholds; > 400 is a P0 audit finding). To actually
> reduce startup context, move the content to a `paths:`-scoped rule, a skill's on-demand
> reference, or a hook.

## What to Exclude

Leave out project descriptions, change logs, org charts, and anything Claude can read from the code.

### Anti-Patterns

| Anti-pattern | Why to avoid it |
|--------------|-----------------|
| overspecification | lowers adherence and hides important rules |
| duplicating formatter settings | tools should remain the source of truth |
| vague advice | impossible to validate |
| contradictory layered rules | creates routing and compliance drift |

### Good vs Bad Rule Shape

```markdown
BAD: Write clean code and care about performance.

GOOD: In React components, use `useMemo` or `useCallback` only when the computation is expensive or a memoized child depends on stable props.
```

## RFC 2119 Wording

Use requirement strength intentionally:

| Keyword | Strength | Typical use |
|---------|----------|-------------|
| `MUST` / `MUST NOT` | absolute | security, data integrity |
| `SHOULD` / `SHOULD NOT` | strong recommendation | best practices |
| `MAY` | optional | preference or local choice |

Sigil should use stronger terms only when the project already treats the rule as mandatory.

## `@path` imports

The directive is a **bare `@path`** (`@./docs/testing-policy.md`). `@import <path>` is not Claude Code syntax — it is silently
treated as prose, and the file never loads.

### Split Criteria

| Split when | Keep inline when |
|------------|------------------|
| resolved total exceeds `200` lines (`300` absolute) | file is under `100` lines |
| different teams own different sections | one team owns the full file |
| domain-specific rules diverge | rules are mostly uniform |
| one section changes much more often | change rate is uniform |

## Hierarchical Precedence

Typical order:

```text
~/.claude/CLAUDE.md
project/CLAUDE.md
project/packages/api/CLAUDE.md
```

More specific files override broader ones. Sigil must avoid creating skill guidance that contradicts a more specific local rule.
