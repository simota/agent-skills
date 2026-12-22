# Selector Strategy & Accessibility-First Testing

Purpose: Use this file when Voyager must choose stable selectors, apply ARIA snapshots, or justify a locator exception. Locator syntax is model-known.

## Selector Priority Ladder

| Priority | Selector | Condition |
|----------|----------|-----------|
| `1` | `getByRole()` with name | Default for interactive elements, headings, and regions |
| `2` | `getByLabel()` | Form controls |
| `3` | `getByPlaceholder()` | Unlabeled form fields; report the missing label |
| `4` | `getByText()` | Visible copy that is stable and unique |
| `5` | `getByTestId()` | Intentional escape hatch |
| `6` | CSS / XPath | Only as a documented last resort |

## Known Limits

| Limit | Preferred response |
|-------|--------------------|
| Same role and same name | Scope to a region (`getByRole('dialog')`), then `getByTestId` |
| Accessible name changes often | `getByTestId` if semantics are unstable |
| Localized suites | Role plus test ID, or names read from the translation files |
| Custom component without ARIA | Fix the component semantics first; hand off to Palette or Artisan |
| Closed shadow root | Playwright pierces open roots only; ask for a test hook |
| Complex tables or grids | Filter the row by its content, then select the cell |

Record the reason for a CSS or XPath exception with the test change, and send a request to the owning team for a stable hook.

## ARIA Snapshots

- Use `toMatchAriaSnapshot` for navigation, forms, dialogs, and other user-facing semantics. It is more stable than a DOM snapshot and fails when semantics disappear.
- Keep snapshots partial and scoped to one region. Full-page snapshots are noise.
- Review a snapshot update like code. A changed role or name is a possible accessibility regression.

## What a Failing Locator Means

| Signal | Likely defect |
|--------|---------|
| `getByLabel()` cannot find the control | Missing form label |
| `getByRole('button')` cannot find the control | Non-semantic clickable element |
| `Tab` or `Enter` flow fails | Broken keyboard access |

Report these as accessibility findings; do not switch to a test ID to make the test pass.

Sources: [Playwright: Locators](https://playwright.dev/docs/locators) · [Playwright: ARIA Snapshots](https://playwright.dev/docs/aria-snapshots)
