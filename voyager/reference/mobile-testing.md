# Mobile Testing Reference

Purpose: Build an E2E test harness around a **shipped mobile application** (an app the team is releasing to users). Validate critical journeys on real or emulated devices, in a CI-scalable way, with device-farm execution for matrix coverage. Covers framework selection, device-farm strategy, Page Object design, locator rules, concrete WebdriverIO + Appium configuration patterns, real-device session capabilities, Playwright mobile-emulation alternatives, and mobile-specific test recipes.

## Cross-Reference

| You need | Read |
|----------|------|
| Cloud session control (tunnels, parallel session caps, credential management, cost-tier strategy), provider integration tables for App Automate / Real Device Cloud / AWS Device Farm / Firebase Test Lab | `cloud-testing.md` |

## Scope Boundary

- **Voyager `mobile`**: E2E harness around a production-bound mobile app. Owns test design, Page Object for mobile, device matrix, device-farm integration.
- **Forge `mobile`**: throwaway mobile PoC (Expo / RN / Flutter), native capabilities stubbed, ≤4h time-box. Not released, not tested at matrix scale.
- **Native**: builds and ships the mobile app — navigation architecture, offline strategy, store review. Owns the app under test.
- **Voyager `playwright`**: mobile-browser emulation of a web app. If the product is a PWA, that recipe is the right tool. `mobile` is for native / React Native binaries.

If the artifact is an `.ipa` / `.apk` / `.aab` being shipped, → `mobile`. If it is Chromium mobile-viewport tests, → `playwright` with emulation.

## Agent Boundary

| Responsibility | Voyager | Vector | Artisan |
|----------------|---------|-----------|---------|
| **Mobile E2E tests** | ✅ Primary | | |
| **Mobile browser tasks** | | ✅ Primary | |
| **Mobile UI components** | | | ✅ Primary |

**Rule of thumb**: Voyager owns mobile E2E test design and execution. Vector handles one-off mobile browser tasks. Artisan implements responsive mobile components.

---

## Framework Selection

| Framework | Pick when | Skip when |
|-----------|-----------|-----------|
| **Detox** | React Native app, fastest feedback (grey-box, syncs with RN bridge), deterministic | Non-RN native app; true black-box required |
| **Maestro** | Cross-platform YAML DSL, lowest authoring cost, excellent for smoke flows, CI-simple | Deep programmatic logic, complex fixtures |
| **Appium** | Cross-platform native + hybrid, widest device matrix, WebDriver-compatible | Team wants minimal YAML DSL; speed over breadth |
| **XCUITest / Espresso** | Platform-native only (iOS-only or Android-only product); tight integration with native build pipeline | Cross-platform suite, shared test authoring |

Default matrix strategy: **Detox for RN smoke** + **Maestro for cross-platform critical paths** + **Appium on device farm** for the release-gate matrix.

### Playwright Emulation vs Real Device

Use Playwright emulation for responsive layout + basic mobile UX. Use real devices (Appium) for native features + real performance testing.

| Feature | Playwright Emulation | Real Device |
|---------|---------------------|-------------|
| **Viewport / user-agent** | ✅ Accurate | ✅ Native |
| **Touch events** | ✅ Simulated | ✅ Native |
| **Device rotation** | ⚠️ Viewport resize only | ✅ Accelerometer |
| **Push notifications** | ❌ Not supported | ✅ Native |
| **Camera / GPS** | ⚠️ Permission grants only | ✅ Native |
| **App install / deep links** | ❌ Browser only | ✅ Native |
| **Performance (real)** | ❌ Desktop CPU/GPU | ✅ Device constraints |
| **Gestures (swipe/pinch)** | ⚠️ Basic via touchscreen | ✅ Native |

## Workflow

```
PLAN       → list critical journeys (login, purchase, onboarding, push-notif handling)
           → pick frameworks per journey (smoke vs matrix vs platform-specific)
           → decide device matrix tier (local sim/emu → device farm → real-device release gate)
           → define real-device flake budget (quarantine bucket separate from logic flake)

AUTOMATE   → Page Object per screen (mobile POM — design around user intent, not view hierarchy)
           → use accessibility IDs (iOS accessibilityIdentifier, Android contentDescription)
           → never use text-based locators for localized strings unless the test is locale-specific
           → stub network at the app boundary (mock server / MSW native / WireMock)

STABILIZE  → retry only transient device noise (ADB disconnect, sim crash); never retry logic failures
           → separate device-specific quarantine from logic quarantine
           → collect video + device logs on failure; wire to CI artifacts

SCALE      → route matrix runs to BrowserStack / Sauce Labs / AWS Device Farm
           → shard by device, not by test
           → release-gate tier = real devices on 3+ OS versions; PR tier = 1 sim + 1 emu
```

## Device Farm Strategy

Farm selection table → `cloud-testing.md`.

Rule of thumb: local simulators/emulators for the dev loop; one farm for the PR-blocking smoke; a second farm / real-device lab for release gate. Never run the PR gate on real devices — flake budget and cost both explode.

## Locator Strategy

Priority: `accessibilityIdentifier` / `testID` > accessibility label > text. Text locators break on localization and A/B copy tests.

## Flake Management

Mobile E2E has **two independent flake sources**:

1. **Logic flake**: race conditions, missing waits, state bleed. Same remediation as web E2E — replace sleeps with condition-based waits.
2. **Device flake**: simulator crashes, ADB disconnects, farm session timeout, network flap. Quarantine separately; retry budget applies only here.

Do not mix the two. A logic flake hidden in a device-flake retry policy ships a bug to production. Tag quarantined tests with `@flaky-device` vs `@flaky-logic`.

## Anti-Patterns

- Running the full device matrix on every PR — 45+ min wait, cost explosion, noise. Keep PR gate on 2 devices, push matrix to nightly + release.
- Text-based locators on localized screens — translation changes break the suite.
- Real push notifications in tests — permission dialog races, APNs/FCM deliverability noise. Stub the push payload at the app boundary.
- Testing with the production backend — rate limits, real charges, real user data. Always route to a staging or mock API.
- One giant `beforeAll` that logs in via UI — slow, flaky, and couples every test to the login screen. Use `storageState` equivalents (Detox: launch-args with auth token; Appium: pre-set keychain/SharedPrefs).
- Skipping biometric / camera / permission tests "because they are hard" — at least stub them; route real-hardware validation to Native.

## CI Shape

- PR tier: 1 iOS sim + 1 Android emu, smoke tag only, < 10 min.
- Nightly tier: 3-5 device classes on a farm, regression + smoke.
- Release gate: real devices on the oldest and newest supported OS versions per platform.
- Never block a PR on the full matrix — cost and flake budget both collapse.

## Handoff

- To **Native**: a failure that reproduces as a bug in the app (not the test).
- To **Voyager `playwright`**: PWA or responsive web in a mobile viewport.
- To **Siege**: load / background-kill / low-memory verification.
- To **Probe**: mobile DAST (reverse-engineering protection, cert pinning bypass checks).

---

## Mobile Test Patterns

- **Rotation**: set the orientation, then assert both layout and preserved state.
- **Push**: inject the payload at the app boundary (`simctl push`, a mock, or a launch argument). Real APNs/FCM delivery is out of a PR gate.
- **Offline**: toggle connectivity through the driver, assert the offline state, restore it in teardown even after a failure.
- **Deep links**: open cold and warm; assert the destination and the back stack.
- **Emulated web swipe or pinch** in Playwright dispatches synthetic events; it does not prove native gesture behavior.

## Framework Status and Traps

| Framework | Current facts |
|-----------|---------------|
| **Appium 4.x** | Needs Node.js 22.22.2+, 24.15+, or 26+. Packages are ESM-only. The Windows driver is replaced by `wincore`. `--allow-cors` became `--allow-insecure=*:cors`. The default log level is `info`. Source: <https://github.com/appium/appium/blob/master/packages/appium/docs/en/guides/migrating-3-to-4.md> |
| **Appium 3.x → 4.x carry-over** | W3C only: every non-standard capability needs the `appium:` prefix. Insecure features need a driver scope (`uiautomator2:adb_shell`). Install only the drivers and plugins in use (`--use-drivers`, `--use-plugins`). |
| **Detox** | New Architecture supported on RN **0.77.x – 0.84.x**; newer RN versions are not fully tested. Pin Detox to a tested combination before an RN upgrade. Source: <https://github.com/wix/Detox> |
| **Maestro** | YAML flows, Maestro Studio, Maestro Cloud, and an MCP server in the CLI (`maestro mcp`). Lowest authoring cost. Use `MAESTRO_CLOUD_API_KEY` in CI; `maestro login` no longer prints a token. |
| **XCUITest / Swift Testing** | XCTest is the default for UI suites. Xcode 27.3 adds UI tests written with Swift Testing and XCUIAutomation; keep existing suites on XCTest, and use Swift Testing for new UI tests only when every CI image has Xcode 27.3+. Source: <https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes> |
| **Espresso + Compose UI Test** | Set `testTagsAsResourceId = true` on a composable subtree so that Espresso and UiAutomator-based tools can find `testTag` nodes. |
| **Robolectric** | Use a release that supports the target SDK: SDK 36 needs 4.16+ and JDK 21. Source: <https://github.com/robolectric/robolectric/releases> |
| **WebDriver BiDi** | Use it on mobile for log and event subscription. Keep production gates on classic WebDriver commands. |

### Adaptive / foldable testing

- Test layouts at every `WindowSizeClass` breakpoint (**compact / medium / expanded**, plus large / extra-large where the app defines them) and at fold/unfold posture transitions. Source: <https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes>
- Release-gate devices: one current book-style foldable (Galaxy Z Fold or Pixel Fold line) and one large-screen iPad with Stage Manager / Split View. Xcode 27.3 adds `XCUIHinge` for hinge-angle control on foldable iPhone.
- Add at least one **fold ↔ unfold posture transition** smoke test. State loss across hinge events is the foldable-specific bug class.

### Privacy Manifest impact on the test harness

- Apple's Privacy Manifest enforcement: **2024-05-01** for new App Store submissions, **2025-02-12** for new privacy-impacting third-party SDKs. Required-reason API categories include disk space, active keyboard, user defaults, file timestamp, and system boot time. Source: <https://developer.apple.com/documentation/bundleresources/privacy-manifest-files> · <https://developer.apple.com/news/?id=3d8a9yyh>
- **Test-side implication**: any XCUITest helper, Appium driver, mock SDK, or analytics-stub bundled into the test target must declare its own `PrivacyInfo.xcprivacy`. App Store Connect aggregates app + SDK manifests; a missing test SDK reason can block a TestFlight build. Add a CI step that diffs the merged manifest before release.
