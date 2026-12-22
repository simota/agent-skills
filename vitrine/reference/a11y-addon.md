# Storybook a11y Addon

Purpose: `a11y` Recipe contract — configuring `@storybook/addon-a11y` so axe-core findings block the right things in CI without being switched off. Addon syntax is model-known; confirm it at <https://storybook.js.org/docs/writing-tests/accessibility-testing> for the installed version.

## Scope Boundary

- IN scope: addon-a11y configuration, per-story rules, CI failure thresholds, role-aware keyboard testing in stories, axe-core rule selection.
- OUT of scope: full WCAG 2.2 audit (delegate to `palette` `a11y` subcommand or `canon`), production-runtime a11y (`palette`), screen-reader testing (manual), color-token contrast design (`muse`), legal compliance (`canon[regulatory]` / `canon`), focus animation (`flow`).

A clean axe report is a **floor**, not a ceiling: it cannot tell whether alt text is meaningful, keyboard order makes sense, or focus is trapped properly.

## Configuration

- Install with `npx storybook add @storybook/addon-a11y`, plus `@storybook/addon-vitest` to run the checks as tests.
- `parameters.a11y.test` decides the effect: `'error'` fails the test in UI and CI; `'todo'` warns in the Storybook UI only and is **silent in CI**; `'off'` skips.
- WCAG 2.2 rules are not in the default set. Vitrine's target is WCAG 2.2 AA, so set `parameters.a11y.options.runOnly` to include `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`.
- `parameters.a11y.config.rules` tunes single rules; `parameters.a11y.context` narrows the checked element (e.g. `[role="dialog"]`).
- The addon disables the `region` rule by default. Re-enable it for full-page stories.
- Webpack-based projects cannot use addon-vitest; run `@storybook/test-runner` with `axe-playwright` there.

## Common Rule Tweaks

| Rule | When to disable | Note |
|------|-----------------|------|
| `region`, `page-has-heading-one`, `landmark-one-main` | Component-isolated stories | Re-enable for page stories |
| `color-contrast` | Never globally | Per-story disable only with token-rationale |
| `aria-required-parent` | Stand-alone child component (e.g., MenuItem alone) | Document the parent context |
| `aria-allowed-attr` | Custom-component temporary phase | Track in a remediation issue |

Every disable is scoped to one story, carries its reason, and expires in 30 days through a tracking issue.

## Failure Thresholds

| Strategy | When |
|----------|------|
| Fail on any violation | New projects starting clean (`test: 'error'` globally) |
| Fail on critical / serious only | Existing projects with backlog |
| Warn-only mode (`'todo'`) | Migration phase; report counts separately, because CI prints nothing |
| Allowlist with expiry | Specific known issues with a date for resolution |

`test: 'error'` does not filter by severity. For a critical/serious gate, set migrated components to `'error'` and the backlog to `'todo'`, or filter by `impact` in a test-runner hook.

For an existing codebase, **start with critical-only**, ratchet to "any" over 3-6 months. Map severity to CI: critical / serious always block; moderate warns; minor logs.

## Coverage Rules

- Every state gets its own story, so state-specific issues are caught.
- Run light and dark themes; a component that passes light-mode contrast may fail dark-mode contrast. High-contrast is optional but valuable for compliance projects.
- Interactive components have a `play` function that tabs to the trigger, activates it by keyboard, and asserts focus and visibility. Import utilities from `storybook/test`.

## Workflow

Install → global rule set → count baseline violations by severity → disable policy → CI threshold → keyboard `play` functions → dark-mode variants → quarterly review of disabled rules.

## Output Template

```yaml
a11y_addon_setup:
  storybook_version: <detected>
  global_config:
    rule_set: wcag22aa
    disabled_globally: []
    disable_rationale: <text>
  ci:
    runner: addon_vitest | test_runner
    threshold: critical_serious_block
    moderate: warn
    minor: log
    expiry_for_disables: 30_days
  story_coverage:
    a11y_run_per_story: <pct>
    interaction_tests_with_a11y: <pct>
    dark_mode_variants: <pct>
  baseline_violations: {critical: 0, serious: 0, moderate: 0, minor: 0}
  remediation_plan:
    critical_serious_resolve_by: <date>
    moderate_resolve_by: <date>
  quarterly_review_date: <date>
```

The setup is complete when every field above is filled from observed results.
