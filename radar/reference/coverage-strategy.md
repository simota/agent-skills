# Coverage Strategy

Purpose: Choose the right coverage signal, enforce safe thresholds, and separate real risk from vanity metrics. Read this when Radar runs in `AUDIT` mode or when a team wants stronger coverage gates.

## Recommended Metrics By Code Type

| Code Type | Primary | Secondary | Target | Notes |
|----------|---------|-----------|--------|-------|
| Business logic | Branch | Line | `85%+` | Default high-value target |
| API handlers | Line | Function | `80%+` | Endpoint breadth matters |
| Utilities / helpers | Branch | Line | `90%+` | Reused code deserves stronger gates |
| UI components | Function | Line | `70%+` | Rendering and interaction are the main concern |
| Generated code | Exclude | — | Exclude | Do not game the metric |
| Config / constants | Exclude | — | Exclude | No logic to test |

## UQS Integration

If coverage must feed the Unified Quality Score (UQS — Nexus's in-run quality-iteration metric, `nexus/reference/quality-iteration.md` § Unified Quality Score), keep the composite weighting intact:

```text
radar_score = (line × 0.4) + (branch × 0.4) + (function × 0.2)
```

That weighting makes branch improvements the highest-leverage change when line coverage is already acceptable.

## Diff Coverage

Use diff coverage to stop new code from lowering quality.

```bash
pip install diff-cover
npx vitest run --coverage
diff-cover coverage/lcov.info --compare-branch=main --fail-under=80
```

Default rule:

- new or changed lines should stay at `80%+`
- do not accept lower diff coverage just because global coverage is high

## Default Global Thresholds

Lines 80, branches 80, functions 75, statements 80 (Vitest `coverage.thresholds`, Jest `coverageThreshold.global`); JaCoCo bundle line ratio `0.80`. Keep a stricter gate when the repo already has one. Emit `lcov` so diff coverage and monorepo merges work.

Exclude generated and config files. Pair every coverage gate with mutation score and assertion review.

## Coverage Ratchet Strategy

Ratchet upward instead of chasing an arbitrary global number.

### Rules

- PR coverage must be `>=` the default branch coverage
- changed modules should not regress below their current baseline
- weak modules should improve incrementally, not be exempt forever

### Per-Module Example

| Module | Current | Minimum For PR | Target |
|--------|---------|----------------|--------|
| core | `88%` | `88%` | `90%` |
| api | `75%` | `75%` | `80%` |
| utils | `92%` | `92%` | `90%` |

## Dead Code vs Untested Code

| Case | Meaning | Action |
|------|---------|--------|
| Untested reachable code | Real behavior with no safety net | Add tests or accept explicit risk |
| Dead code | Behavior no caller can reach | Confirm with static analysis, then route to Sweep or Void if cleanup is intended |

Do not raise coverage by testing code that should be deleted.
