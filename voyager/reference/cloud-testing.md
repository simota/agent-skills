# Cloud Testing Services

Purpose: Use this file when Voyager must run browser **or native mobile** suites on BrowserStack, Sauce Labs, TestMu AI (formerly LambdaTest), AWS Device Farm, Firebase Test Lab, or a similar cloud matrix. Connection strings and capability syntax change; copy them from the provider's current documentation, not from memory. For framework choice and mobile patterns, start at `mobile-testing.md`.

## Agent Boundary

| Responsibility | Voyager | Gear | Scaffold |
|----------------|---------|------|----------|
| **Cloud test config** | ✅ Primary | | |
| **CI + cloud integration** | ✅ E2E config | ✅ Pipeline | |
| **Cloud account/infra** | | | ✅ Primary |

## Selecting a Farm

| Choose | When | Watch for |
|--------|------|-----------|
| **BrowserStack App Automate** | Broadest real-device matrix; bundled App Percy visual AI; iOS + Android parity required | Per-minute cost scales fast; prune the matrix before enabling |
| **Sauce Labs Real Device Cloud** | Enterprise SSO / SAML; deep device logs; already on Sauce for web | iOS pool capacity fluctuates at release time |
| **AWS Device Farm** | AWS-native shop with CodeBuild / CodePipeline; cost-sensitive steady-state regression | Slower session acquisition |
| **Firebase Test Lab** | Android-heavy matrix, Robo crawler for exploratory smoke, cost as the primary driver; also runs XCTest and Game Loop tests on iOS | Smaller iOS catalog; not a remote WebDriver endpoint |
| **TestMu AI HyperExecute** | Modular billing per capability; KaneAI generative authoring; web + mobile in one vendor | Combined seat cost; confirm the scope before enabling |

## Cloud vs Local

Use local for development and CI smoke tests. Use cloud for the cross-browser matrix and real devices.

| Tier | Browsers | Use When | Est. Minutes/Run |
|------|----------|----------|-----------------|
| **Smoke** | Chrome (local) | Every PR | 2-5 min |
| **Core** | Chrome + Safari + Firefox (cloud) | Main branch | 10-15 min |
| **Full** | + Mobile Safari + Mobile Chrome (cloud) | Release | 20-30 min |

- Trigger cloud runs on `main`, on a schedule, or on a PR label (`cloud-test`); select tests with a tag such as `@cross-browser`.
- Cap shards at the plan's parallel-session limit; more shards only queue.
- Playwright on a cloud grid must use a client version that the provider supports. Check it before upgrading Playwright.
- Playwright WebKit is not Safari. A Safari sign-off needs real Safari or a real iOS device.

## Security

- Keep provider credentials in CI secrets only. Rotate access keys quarterly.
- A capability URL that contains the access key must not reach logs, traces, or reports.

## Troubleshooting

| Issue | Response |
|-------|---------|
| Timeout on cloud only | Raise the timeout by 50% for the cloud project, not globally |
| Flaky on cloud only | Fix the wait condition; avoid `networkidle` |
| Tunnel fails | Wait for the tunnel's ready signal instead of a sleep; check the corporate proxy |
| High cost | Apply the tier table above |
