# Chromatic Platform

Purpose: `chromatic` Recipe contract — baseline approval, TurboSnap, monorepo routing, and snapshot budget. CLI and action syntax is model-known; confirm it at <https://www.chromatic.com/docs/>.

## Scope Boundary

- IN scope: Chromatic project setup, baseline approval flow, TurboSnap, branch comparison, monorepo project routing, webhook integration, snapshot budget.
- OUT of scope: generic VRT methodology (`vrt`), Percy / Loki / Playwright VR (different platform), Storybook addons broadly (`a11y` / `coverage`), image comparison theory.

Setup has cost implications: ask first (`SKILL.md` § Boundaries).

## CI Rules

- Use `chromaui/action`, pinned to a major or exact version, with `actions/checkout` at `fetch-depth: 0`. In `pull_request` workflows also check out the PR head `ref`; otherwise TurboSnap cannot detect the changed files.
- The project token comes from the CI secret store.
- By default the CLI exits 0 when changes are detected. Set `exitZeroOnChanges: false` when unaccepted changes must fail the job.
- `autoAcceptChanges: <branch>` accepts everything on that branch as baseline. Use it only for a protected branch whose changes were already reviewed in PRs.

## TurboSnap

- On by default for Storybook builds from Chromatic CLI 19; earlier CLIs need `onlyChanged: true`.
- Needs a Webpack or Vite dependency graph, full git history, and a valid lockfile in sync with `package.json`.
- Full rebuild triggers: Storybook `main` / `preview` files and anything `preview` imports, static-dir files, `--externals` matches, dependency changes without a valid lockfile, a new browser.

## Baseline Approval

| State | Action |
|-------|--------|
| Story changed | PR check shows visual diff |
| Reviewer approves | Story baseline updates on merge |
| Reviewer denies | PR blocked; developer fixes |
| Manual baseline override | Rare; redesign branches only — never "to clear noise" |

- **Designer + engineer** review major changes together; an **engineer alone** may approve 1-2 trivial stories; the **component owner** approves owned components.
- No self-approval, and never a reviewer pool of one.
- Design-token changes surface as diffs in every dependent story: review the token change once with `Muse`, then accept the dependents.

## Monorepo Routing

| Strategy | Use when |
|----------|----------|
| One combined Storybook, one project | One team, or a small number of packages |
| One Chromatic project per Storybook, token per workflow | Independent ownership; each posts its own build status |

Use `--untraced` globs (relative to the repository root) to ignore other packages. Ignoring lockfiles hides dependency-driven changes. For a UI library consumed by apps, Storybook Composition refs must point at a versioned build.

## Snapshot Budget

A captured snapshot bills 1, a TurboSnap copy 0.2, a bypassed build 0. Free covers 5,000 billed snapshots a month on Chrome only; paid plans add Safari, Firefox and Edge ([pricing](https://www.chromatic.com/pricing), read 2026-12-22 — confirm before quoting). Snapshots multiply by stories × modes × browsers.

| Lever | Rule |
|-------|------|
| Skip | `parameters.chromatic.disableSnapshot: true` for debug, performance and unstable stories |
| Viewports / themes | Two widths by default (320 and 1200) through `modes`; light + dark |
| Browsers | Extra browsers only for components with known browser-specific bugs |
| Animation | `pauseAnimationAtEnd`, or `delay` to settle; otherwise one story per state |
| Data | Deterministic mocks for loading states |

## When NOT to Use Chromatic

| Scenario | Alternative |
|----------|-------------|
| Strict on-prem requirement | Playwright VRT or Loki |
| Page-level full-page screenshots | Playwright VRT / Percy |
| Cross-browser required and budget tight | Playwright VRT |

## Output Template

```yaml
chromatic_setup:
  project_token_secret: CHROMATIC_PROJECT_TOKEN
  monorepo_strategy: single | per_storybook
  projects: [{id: <id>, path: <path>, base_branch: main}]
  ci: {action: <pinned version>, fetch_depth: 0, turbosnap: true, fail_on_changes: <bool>}
  approval_policy: {reviewers: [designer, engineer], deny_blocks_merge: true, auto_accept_branch: <branch or none>}
  modes: {viewports: [320, 1200], themes: [light, dark]}
  skip_patterns: []
  webhooks: {}
  budget: {plan: <plan>, snapshots_monthly_cap: <n>, expected_usage: <n>}
  quarterly_review_date: <date>
```

Review denied builds, time-to-approve and snapshot cost quarterly.
