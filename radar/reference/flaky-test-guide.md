# Flaky Test Guide

Purpose: Diagnose, stabilize, and monitor nondeterministic tests. Read this when a test passes sometimes and fails sometimes, especially in CI.

## Common Causes And Fixes

| Cause | Symptom | Preferred Fix |
|------|---------|----------------|
| Race condition | Passes locally, fails in CI | Explicit async synchronization, proper await points |
| Timing dependency | Intermittent timeout | Fake timers, deterministic clocks |
| Order dependency | Fails when isolated or shuffled | Reset state in `beforeEach` / `afterEach` |
| Shared state | Only fails after other suites | Isolate data and global state |
| Real network | Slow or inconsistent failures | MSW or boundary mocks |
| Date / locale / timezone | CI-only formatting or calendar failures | Fix `TZ`, locale, and mocked time |
| Viewport / environment | Different runners, different result | Explicit config in test setup |

Replace every sleep with a wait on a condition or a fake timer. In CI set `TZ=UTC` and a fixed locale, reduce worker count before raising timeouts, and use one documented multiplier (default 3×) for CI-only timeouts.

## Retry Strategy

Retries are for diagnosis and temporary containment, not the final fix.

### CI Defaults

| Tool | Suggested Setting |
|------|-------------------|
| GitHub Action wrapper | `max_attempts: 3` |
| Vitest | `retry: process.env.CI ? 2 : 0` |
| Jest | `retryTimes: process.env.CI ? 2 : 0` |
| pytest | `--reruns 3 --reruns-delay 2` |

## Quarantine Rules

Only quarantine when the team cannot fix immediately and there is a linked follow-up.

```typescript
test.skip('flaky: payment webhook processing', () => {
  // PROJ-1234: race condition in webhook handler
});
```

Never skip silently.

## Prevention Checklist

- no real timers when fake timers are possible
- no real network calls in non-E2E tests
- no shared mutable state across tests
- no time, locale, or timezone assumptions
- no hidden dependency on run order
- no arbitrary delay in place of a condition
- test passes in isolation and across repeated runs

## Statistical Detection

### Repeated Execution

```bash
npx vitest run --repeats=10   # Vitest 5; on earlier versions set the `repeats` test option
pytest --count=10
go test -count=10 ./...
cargo nextest run --retries 0 -j 1
```

### Health Metrics

| Metric | Healthy | Warning | Critical |
|--------|---------|---------|----------|
| Flaky Rate | `< 1%` | `1-5%` | `> 5%` |
| MTBF | `> 50 runs` | `10-50` | `< 10` |
| Flaky Clusters | `0` | `1-2` | `> 2` |

## Escalation Rules

- If a suite is flaky and root cause is still unknown after repeated runs, collect logs and move to `FLAKY` mode.
- If retries hide a real functional failure, remove retries and investigate immediately.
- Start an investigation when the flaky rate passes `2%` over a rolling window.
- If the flaky rate exceeds `5%`, treat it as a release-risk issue, not a local annoyance.

## Quarantine-First Policy

Blind retries hide signal and let real regressions slip through alongside genuine flakes. The preferred posture is **quarantine first, then fix**:

1. **Detect** with rerun statistics (`vitest run --repeats`, `pytest --count`, `cargo nextest --retries 0 -j 1`).
2. **Quarantine** with an explicit `test.skip` linked to a ticket — never silently `xfail`.
3. **Run quarantined tests in a separate CI lane** so they cannot block PRs but also cannot be forgotten — fail the build when the quarantine queue exceeds the policy threshold (default: `1%` of total tests).
4. **Fix at root** with the table at the top of this file; do not rely on `retry: 2` as the steady state.

Track the quarantine queue in the CI platform's test-insights dashboard rather than in code comments.

## AI Codegen Failure Mode: Tests That Cannot Detect Regressions

When the underlying test was AI-generated (Claude Code / Cursor / Copilot agents), the most common reason for "passes locally, fails in CI" is *not* a race condition — it is that the assertion only checks call-shape, not behavior, and CI exposes a difference the test was never going to detect. Before running the flaky playbook on an AI-generated test:

- Verify the test fails when the relevant production code is mutated (`mutation-testing.md`).
- Verify the test asserts on **business outcome**, not on mock-call sequence or string contents of a synthesised log line.
- If neither passes, the test is not flaky — it is structurally insufficient; rewrite rather than stabilise.

## Root-Cause Taxonomy (FlakyGuard classes)

Moved from `SKILL.md` § Core Contract 2026-08-20. Classify before fixing; never auto-fix inside a CI loop — propose a diff to a human-reviewable branch.

| Class | Cause |
|-------|-------|
| (a) | test-order dependency |
| (b) | async / timer race |
| (c) | network / clock non-determinism |
| (d) | DB state leak |
| (e) | random seed leak |
| (f) | parallelisation contention |
