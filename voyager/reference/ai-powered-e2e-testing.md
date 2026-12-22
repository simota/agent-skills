# AI-Powered E2E Testing

Purpose: Use this file when Voyager must plan, generate, review, or heal tests with AI assistance. Tool versions and prices move monthly; read the vendor page before quoting one.

## AI Delivery Modes for Playwright

| Mode | Primary use | Tradeoff |
|------|-------------|----------|
| `@playwright/cli` with skills | Coding-agent integration (Claude Code / Codex / Cursor) at scale; about 27K tokens per task in a published comparison | Snapshots on disk, agent reads selectively; preferred default |
| Playwright MCP | Autonomous agents that need persistent browser state or the MCP protocol; about 114K tokens per task | Richest context, highest token cost |
| Playwright Test Agents | Plan → generate → heal loops inside the coding agent | Valuable only once auth, locators, and fixtures are stable |
| Chrome DevTools MCP | Debugging, performance, and network observation | Observation plane; pair it with one of the action modes above |
| Midscene.js | Vision-only surfaces: canvas, non-DOM, cross-platform native | Use when the accessibility tree is unavailable |

- **Default: `@playwright/cli`** when the host is a coding agent (`playwright-cli install --skills=claude`).
- **Test Agents** only when the suite already has stable auth, locators, fixtures, and a human review gate.
- Drive the page through accessibility semantics, not through screenshots, whenever the tree is available.

## Playwright Test Agents

### Agent Roles

| Agent | Responsibility | Input | Output |
|-------|----------------|-------|--------|
| Planner | Explore the app and draft a test plan | Natural-language request | Markdown plan in `specs/` |
| Generator | Convert the plan into test code | Markdown plan | TypeScript tests in `tests/` |
| Healer | Attempt to repair a failing test | Failing test plus error context | Updated test code |

### Setup

```bash
npx playwright init-agents --loop=claude   # or codex, vscode, opencode
```

The command writes agent definitions into the repository. Regenerate them after each Playwright upgrade. Drive the agents from the coding agent, not from `playwright test` flags:

1. Give the Planner a request, a seed test (`tests/seed.spec.ts`) that sets up fixtures and auth, and an optional PRD. Review `specs/<name>.md`.
2. Give the Generator one reviewed plan. Review `tests/<name>.spec.ts`.
3. Give the Healer one failing test. Review its patch. A skipped test means that the Healer judged the functionality broken: file it.

## Primary Blocker: Authentication

Largest adoption blocker:
- AI agents cannot explore behind auth walls without prior setup.
- `storageState` or equivalent auth fixtures must already exist.
- Re-authenticating on every run can trigger rate limits or security alerts.

Required mitigations:
- Save auth state in `auth.setup.ts`.
- Load auth in the seed test through project dependencies.
- Prefer dedicated test-only auth tokens or accounts.

## Review Rules for AI-Generated Tests

### Unresolved Risks

| Risk | Effect | Required control |
|------|--------|------------------|
| Test explosion | CI cost grows faster than value | Tagging and pruning |
| Weak business assertions | Tests verify rendering but not correctness | Human-defined acceptance criteria |
| Architecture drift | Duplicated helpers, mixed locator styles, weak assertions | Mandatory human review |
| Debug hallucination | Wrong root-cause explanations sound plausible | Human validation of evidence |
| Stateful workflow complexity | Permissions, onboarding, and multi-step flows are mis-modeled | Human-designed plan plus AI assistance |

### AI Test Review Checklist

```markdown
## AI-Generated E2E Test Review

### Required checks
- [ ] Do assertions verify business behavior?
- [ ] Can the test run independently?
- [ ] Do selectors use `getByRole`, `getByLabel`, or `getByTestId`?
- [ ] Does the test avoid `waitForTimeout()`?
- [ ] Does the test name describe user behavior?

### Architecture checks
- [ ] Does the test follow the existing Page Object Model?
- [ ] Does it reuse existing helpers and fixtures?
- [ ] Is the locator strategy consistent with the suite?
- [ ] Is test data created through APIs or factories?
```

## Team-Based AI Testing

Parallel AI roles work when responsibilities are explicit and routed to the right surface:
- **Functional agent** — happy-path verification through `@playwright/cli` or Playwright MCP (action plane).
- **Accessibility agent** — WCAG checks via axe-core + Intelligent Guided Tests. Acknowledge the ~57% automation ceiling (Deque); do not let an AI agent claim "a11y covered" from automation alone.
- **Performance agent** — Core Web Vitals + Lighthouse via **Chrome DevTools MCP** `performance_start_trace` / `performance_stop_trace` (observation plane).
- **Visual regression agent** — Applitools / App Percy / Chromatic. Pick by tier: pixel-diff (icons), perceptual (Storybook stories), visual AI (complex layouts).
- **Browser agent for cross-site or RPA-shaped journeys** — Stagehand / Skyvern / Browser-Use in an isolated cloud browser.
- **Security probing** is *not* a Voyager role — route to Sentinel / Probe / Vigil. Do not embed security payloads in functional tests.

### Picking the right AI testing surface

- Existing Playwright suite + coding-agent host → **`@playwright/cli`**, escalate to Test Agents for plan → generate → heal loops.
- Existing Cypress suite + non-engineer authors → **`cy.prompt`** (`cypress-guide.md`).
- Browser-agent product without a test repo, many sites → **Stagehand** (developer-first) or **Browser-Use** (open source).
- RPA-shaped workflow (form-filling, document downloads, credential vault) → **Skyvern**.
- Cross-app journeys that leave the browser → **Anthropic Computer Use** or **OpenAI CUA**, sandboxed, with prompt-injection scanning.
- Canvas / non-DOM / cross-platform native targets → **Midscene.js** (or Maestro for mobile only; see `mobile-testing.md`).
- Observation / debugging / performance during AI runs → **Chrome DevTools MCP** alongside the action layer.
- Self-healing service on an existing Playwright repo → prefer one that commits a source-level fix as a reviewable PR. Reject a platform whose tests cannot be exported as code, unless the user accepts the lock-in.

Vendor accuracy and maintenance-saving figures are directional. Pilot on the user's own suite before adoption.

## Adoption Roadmap

| Phase | Action | Risk |
|-------|--------|------|
| 1: Foundations | Standardise on `getByRole` / `getByLabel` / `getByTestId`, stabilise the config, lock auth via `storageState` / `cy.session` | Low |
| 2: CLI-assisted exploration | Drive the app from the coding agent; review every generated step | Low–Medium |
| 3: Planner / Generator (or `cy.prompt`) | Agent emits plans and specs; a human reviews each spec before merging | Medium |
| 4: Healer integration | Controlled auto-repair on a quarantined tier; a human merges every rewrite | Medium–High |
| 5: Full loop | Unattended plan → generate → run → heal, only on suites that already met the metrics of phases 1–4 | High |

Do not jump to phase 5 before the suite has stable auth, selectors, a data strategy, receipts (screencast or trace), and a review gate. Track flake rate, token spend, and self-heal rewrite volume as gating metrics between phases.

## Cost Metrics

Track:
- Token cost per generated or repaired test
- Monthly AI test spend
- Human review time
- Flaky rate and false-positive rate

## Native Mobile AI Testing

Use this section when the artifact is `.ipa`/`.apk`/`.aab` and AI assistance is in scope.

| Tool | What it does | Watch for |
|------|--------------|-----------|
| **Applitools Eyes** | Visual AI with strict / layout / content match modes on iOS + Android | Per-checkpoint cost; needs deterministic data |
| **App Percy** (BrowserStack) | Visual regression on App Automate real devices | Lock-in to BrowserStack; fewer match modes |
| **testRigor** | Plain-English specs; finds elements by look and meaning | Test bloat; verify business assertions, not just rendering |
| **Mabl** | Learns from execution history; locator self-heal | Self-heal can mask regressions if the review gate is weak |
| **Maestro AI test analysis** | LLM failure summary in Maestro Cloud | Root-cause claims need human validation |
| **Maestro MCP** (`maestro mcp`, ships in the CLI) | A coding agent drives a live device and writes flows | Agent-authored flows still need the review gate below |

**Heal at authoring time, not at run time.** The durable version of self-healing is the agent picking a stable selector (accessibility identifier over text/coordinates) *while writing the test* — not a runtime engine silently substituting a locator on a suite that already shipped. Maestro's own framing of agentic testing is that "the agent fixes its own selector while it is writing the test, not while the test is running later" (<https://maestro.dev/insights/self-healing-tests-fixing-flaky-ui-automation>). Runtime healing remains useful as a signal — but a heal event is a **finding to triage**, not a pass; keep it surfaced in the report (see the review gate below).

### When to choose what

- **Visual regression on a real-device matrix** → App Percy if you are already on BrowserStack; Applitools Eyes when you need richer match modes or design-side Figma comparison.
- **Plain-English authoring on iOS + Android by non-engineers** → testRigor; verify business assertions during review.
- **Self-healing with low ceremony on existing native suites** → Mabl.
- **AI assistance inside an existing Maestro flow set** → MaestroGPT / Maestro AI test analysis. Lowest authoring friction when Maestro is already adopted.

### Review gate for native AI tests

Same as the web review checklist above, plus mobile-specific:
- [ ] Locator strategy is `accessibilityIdentifier` / `testID` / `contentDescription` — not text on a localized screen.
- [ ] Visual diffs mask **dynamic regions** (timestamps, signal bars, battery, push banners) before adjusting numeric thresholds.
- [ ] Self-heal events are surfaced in the report so silent regressions cannot ride along.
- [ ] AI-suggested tests respect the two-axis flake taxonomy (logic vs device) — see `mobile-testing.md`.
