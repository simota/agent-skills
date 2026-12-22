# Cypress Delta

Purpose: Use this file when a project already relies on Cypress and Voyager must extend or maintain that suite. Project setup, custom commands, `cy.intercept`, and `cy.session` syntax is model-known.

## When to Choose Cypress vs Playwright

Playwright is the default for new projects. Choose Cypress when (a) the team already runs a Cypress suite, (b) component testing with the Cypress Cloud dashboard / UI Coverage is in scope, or (c) `cy.prompt` natural-language authoring is wanted alongside the existing Cypress workflow. Parallel execution across machines needs Cypress Cloud; WebKit coverage and multi-tab flows favor Playwright.

## Local Rules

- Match the installed major version before writing code; run the official migration guide for each major crossed (`https://docs.cypress.io/app/references/migration-guide`).
- Authenticate with `cy.session` over the API, not through the UI in every test.
- Alias and wait for requests (`cy.wait('@alias')`); never `cy.wait(<ms>)`.
- Retries belong in `runMode` only. A test that passes on retry goes to flake triage.
- `cypress-axe` covers automated rules only; the 57% ceiling and guided checks in `visual-a11y-testing.md` apply here too.

## Cypress 16 Traps

| Change in 16.0 | Action |
|----------------|--------|
| Node.js 22, 24, or 26+ required | Update CI images first |
| `Cypress.env()` and `allowCypressEnv` removed | `cy.env()` for sensitive values, `Cypress.expose()` for public ones |
| `cy.exec()` removed | Use `cy.task()` |
| `cy.end()` removed | Delete the calls |
| `keystrokeDelay` default is 0 ms (was 10 ms) | Set a per-command `delay` where the app needs it |
| Cookie and storage getters are queries | Overwrite with `Cypress.Commands.overwriteQuery()` |
| `Cypress.config()` for viewport or `blockHosts` during a test throws | `cy.viewport()` or test configuration |
| Chromium uses the native network | Recheck `cy.intercept` assertions on `httpVersion`, compression headers, and `304` |
| Component testing floors: Vite 8, Angular 21, Next.js 15.0.4 | Upgrade the framework before Cypress |
| Electron deprecated as a test browser | Pin an installed browser in CI |

From 15.0: Firefox runs through WebDriver BiDi only, `cy.stub(obj, 'method', fn)` is removed (use `.callsFake()`), and `Cypress.SelectorPlayground` is `Cypress.ElementSelector`.

## `cy.prompt()`

`cy.prompt` takes an **array** of steps and generates Cypress commands from the live DOM. It needs a Cypress Cloud login or a record key, works in E2E tests only, and has been in beta since 15.13. Generated code is cached; when a selector or text changes, the step self-heals on the next run.

```typescript
cy.prompt(
  ['visit /login', 'type {{password}} in the password field', 'click the login button'],
  { placeholders: { password } },
);
```

- Pass credentials and changing values through `placeholders`. A literal in a step goes to the AI and invalidates the cache.
- Steps in English only. Changing an early step regenerates the prompt.
- For a critical path, save the generated code from the Command Log into the spec and review it like hand-written code.

### Review checklist for `cy.prompt`-authored tests

- [ ] Each flow has at least one explicit business assertion outside the prompt.
- [ ] "Self-healed" tags in the Command Log or Cypress Cloud are reviewed as findings, not accepted as passes.
- [ ] Generated selectors respect the project's `data-testid` convention (configure `ElementSelector`).
- [ ] No critical-path test relies *only* on `cy.prompt`; pair it with a deterministic check (URL, API state, persisted record).
- [ ] Payments and other side-effecting requests are stubbed before `cy.prompt` drives the page.

Reference: `https://docs.cypress.io/api/commands/prompt`

## UI Coverage

Use UI Coverage and its generated tests to close gaps, not as the primary authoring surface. Coordinate with `pulse` for KPI tracking and `judge` for the quality gate. The cross-tool comparison and the shared AI review gate are in `ai-powered-e2e-testing.md`.
