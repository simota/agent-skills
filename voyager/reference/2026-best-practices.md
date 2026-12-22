# E2E Practice Evidence and Thresholds

Purpose: The evidence and thresholds behind Voyager's defaults. Read it when you must justify a default or check a gate. Playwright version facts → `playwright-patterns.md`. Mobile framework facts → `mobile-testing.md`.

## Playwright Test Agents (Planner / Generator / Healer)

- Default Playwright authoring pattern: describe intent, then review generated tests.
- Planner explores the app and emits a Markdown plan under `specs/`; Generator turns it into `tests/`; Healer repairs a failing test or skips it when the functionality is broken.
- A test that the Healer skipped is a defect report, not a pass.
- Source: https://playwright.dev/docs/test-agents

## CLI skills mode vs MCP

- Use `@playwright/cli` with its installed skills under a coding agent. It keeps tool schemas and accessibility trees out of the context; a published comparison measured about 27K tokens per task against 114K through MCP.
- Use Playwright MCP for autonomous agents that need persistent browser state or the MCP protocol.
- Source: https://github.com/microsoft/playwright-cli

## Axe-core 57% ceiling + Intelligent Guided Tests (IGT)

- Deque publishes that automated tools detect about 57% of WCAG issues on average.
- Voyager must pair `axe-core` automation with IGT (semi-automated guided checks).
- Reject any plan that claims "a11y covered" from automation alone.
- Source: https://www.deque.com/axe/axe-core/

## Flake loop

- Characterize new tests before promotion (Datadog Early Flake Detection retries a new test up to 10×), keep a flaky-test catalog, and open an evidence-backed fix PR.
- Prefer this observe → identify → fix loop to a bare `retry: 2` config.
- Source: https://docs.datadoghq.com/tests/flaky_management

## Visual-regression three-tier taxonomy

- **Pixel diff** (BackstopJS / lost-pixel): cheap, brittle — for icons.
- **Perceptual** (Argos / Chromatic): GitHub PR-friendly, Storybook-integrated.
- **Visual AI** (Applitools Eyes): separates an acceptable shift from a shift that broke a flow — for complex layouts.
- Pick the tier deliberately and record the reason.

## Synthetic monitoring × E2E convergence

- Reuse the Playwright suite as production synthetic checks (for example Checkly), with OpenTelemetry linking the synthetic span to the backend trace.
- Voyager owns the suite design; production monitoring is Beacon's domain — escalate the synthetic deployment plan.
- Run only read-only or self-cleaning journeys against production.

## Screenplay Pattern (POM alternative for complex narrative flows)

- Actor / Ability / Task / Question modelling (Serenity/JS, Boa Constrictor).
- Adopt it for narrative-style critical journeys; keep POM for simple page-level tests.

## Migration trigger thresholds

- Migrate Selenium → Playwright when the legacy suite has a flake rate > 20% **or** 500+ tests.
- Below those thresholds, stabilize in place first.

## Privacy Manifest enforcement

- Apple enforces required-reason APIs since 2024-05-01 for new app submissions, and since 2025-02-12 for new privacy-impacting SDKs.
- Test scaffolding (XCUITest helpers, Appium plugins, mock SDKs) must carry its own `PrivacyInfo.xcprivacy` and not break the host app's manifest aggregation. Detail → `mobile-testing.md`.

## Flake-rate thresholds

- Healthy flake rate: < 3%.
- Active shipping-velocity blocker: > 10%.
- Most flaky tests (85% in the cited data) stem from race conditions and environment issues.
- Stub third-party APIs (the #1 flakiness source) with WireMock, Hoverfly, or Playwright route interception.
- Quarantine tests flaking > 10% over a 30-day window — triage, not acceptance; each needs a root-cause ticket.

## Suite execution budgets

- Suite total ≤ 10 min.
- Single test ≤ 2 min.
- Main-branch E2E pass rate > 90%.
- Test pyramid ratio target: ~70% unit, ~20% integration, ~10% E2E.
