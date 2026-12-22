# Playwright Delta

Purpose: Local contract and version traps for Playwright-based Voyager work. Config, Page Object, fixture, and assertion syntax is model-known.

## Suite Contract

- Layout: `e2e/fixtures/`, `e2e/pages/` (Page Objects by user intent), `e2e/tests/<journey>/`. Follow the repository's layout when one exists.
- Authenticate once in an `auth.setup.ts` project and reuse `storageState`; keep one state file per role. Save IndexedDB too when the app stores tokens there (`indexedDB: true`). Never commit state files.
- Create data through the API or a factory with unique values per test. Do not depend on another test's data.
- Wait with web-first assertions, `waitForURL`, or a specific `waitForResponse`. Do not use `waitForTimeout`, and do not use `networkidle` as a readiness signal.
- Use `expect(...).toPass()` or `expect.poll` for eventual consistency, with an explicit timeout.
- CI: `forbidOnly: true`, `trace: 'on-first-retry'`, blob or HTML report uploaded as an artifact.
- Tag tests with the `tag` option (`@critical`, `@smoke`, `@regression`) and select them with `--grep`.
- Use Playwright's own device descriptors for mobile-web emulation. Native binaries belong to `mobile-testing.md`.

## Flake Control

| Setting | Use |
|---------|-----|
| `retries` in CI + `failOnFlakyTests: true` | A pass on retry still fails the run, so instability stays visible |
| `--repeat-each=10` on one file with `trace: 'on'` | Reproduce a suspected flake |
| `--shuffle` (1.64+) | Find order dependence; rerun with the printed seed |
| `lock: '<name>'` on a test or group (1.63+) | Serialize tests that share one external resource, without `mode: 'serial'` |
| `retryStrategy: 'isolated'` (1.62+) | Rerun failures alone to separate interference from real defects |

## Version Map

Current release: **1.66** (2026-12-10). Check `https://playwright.dev/docs/release-notes` before you rely on a feature, and match the browser images to the installed version.

| Since | Fact that changes Voyager's output |
|-------|------------------------------------|
| 1.56 | Test Agents through `npx playwright init-agents --loop=<client>`; `page.consoleMessages()`, `page.pageErrors()`, `page.requests()` |
| 1.57 | Chromium channel is Chrome for Testing; `page.accessibility` removed; `webServer.wait` matches server output with `{ stdout: /regex/ }`; Speedboard report tab |
| 1.58 | `_react` / `_vue` selectors and the `devtools` launch option removed |
| 1.59 | `page.screencast`, `browser.bind()`, `--debug=cli`, `npx playwright trace`; `@playwright/experimental-ct-svelte` removed |
| 1.60 | `locator.drop()` for external files or data (not element-to-element drag; use `dragTo`), `context.tracing.startHar()`, `test.abort()`; `Locator.ariaRef()` removed |
| 1.61 | Virtual WebAuthn passkeys through `context.credentials` |
| 1.62 | Component testing moves to stories and a gallery page with the built-in `mount` fixture |
| 1.63 | `@playwright/experimental-ct-react` and `-vue` get no further updates |
| 1.64 | Device descriptors forward `screen`; `--update-snapshots=missing` passes the run |
| 1.65 | Node.js 20 no longer tested; use 22, 24, or 26 |
| 1.66 | Conditional retries by error message; per-project `webServer`; aria snapshots include `[required]`, so refresh baselines after the upgrade |

## Agentic Evidence

```typescript
await page.screencast.start({ path: 'artifacts/checkout.webm' });
await page.screencast.showActions({ position: 'top-right' });
await page.screencast.showChapter('Cart review');
// ... drive the journey ...
await page.screencast.stop();
```

- Use `page.screencast` for a reviewable receipt with chapters and action labels; use the `video` option for whole-test recording.
- Read a failing trace from the CLI: `npx playwright trace open <zip>`, `trace actions --grep=<text>`, `trace action <n>`, `trace snapshot <n> --name after`, `trace close`.
- Attach an agent to a paused test: run `npx playwright test --debug=cli`, then `playwright-cli attach <id>`.
- Record the journey with synthetic data only; receipts and traces contain form values and tokens.

Component testing → `component-testing.md`. Test Agents and the adoption ladder → `ai-powered-e2e-testing.md`.
