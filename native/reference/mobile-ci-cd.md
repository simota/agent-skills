# Mobile CI/CD

**Purpose:** Pipeline contract for pure-native iOS Swift / Android Kotlin. Fastfile, Gradle and workflow syntax are model-known; use the project's installed tool versions.
**Read when:** Configuring build automation, test execution, or store deployment.

Expo, EAS and OTA update services are outside pure-native delivery; do not prescribe them. `Gear` owns the pipeline implementation; send requirements through `NATIVE_TO_GEAR_HANDOFF` (`reference/handoffs.md`).

## Platform Choice

| Need | Pick |
|------|------|
| iOS/macOS only, Swift/SwiftUI, Apple-managed signing | Xcode Cloud (no Android builds) |
| Both platforms from one set of lanes, or local/CI parity | Fastlane |
| Existing GitHub Actions estate, custom steps | GitHub Actions — macOS runner for iOS, any runner for Android |

## Signing

| Situation | Method |
|-----------|--------|
| iOS team project | Fastlane Match, `readonly: true` in CI |
| iOS solo / small team | Xcode automatic signing |
| iOS enterprise | Manual profiles from the developer portal |
| Android, all new apps | Play App Signing with a separate upload key |
| Android legacy app | Self-managed keystore |

Carry names and secret-store references only; never put keys, profiles or service-account files in the repository.

## Pipeline Rules

- Lint, static analysis and unit tests gate every build job; store uploads run from the main or release branch only.
- iOS uploads go to TestFlight first; the App Store lane submits with automatic release off, so release stays a separate decision.
- Android uploads go to the internal track first; promotion to production starts as a staged rollout, never at 100%.
- Build numbers / `versionCode` increment in CI, never by hand.
- Rollout percentages, halt triggers and hotfix flow → `reference/release-rollout.md`.
- App Store uploads must use the SDK floor in `reference/modern-stack.md` § OS version / performance baseline; pin the CI image's Xcode accordingly.
