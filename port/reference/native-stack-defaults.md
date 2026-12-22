# Native Stack Defaults

Default native stacks for Port blueprints. Deviate only when the survey reveals a constraint (existing native code, regulatory requirement, SDK floor). Document deviations in the blueprint.

## Stack Table

| Layer | iOS | Android |
|-------|-----|---------|
| Language | Swift 6 language mode (strict concurrency, default MainActor isolation for new projects) | Kotlin 2.4+ (K2 compiler default) |
| UI | SwiftUI + **Liquid Glass** (applied by default when built with the iOS 26 SDK or later). UIKit interop only when required | Jetpack Compose + **Material 3 Expressive** (most components stable since `material3:1.5.0`, 2026-11; `LoadingIndicator` and `MaterialShapes` still experimental there). Pin through the Compose BOM |
| Architecture | **MV / MVVM / MVVM-C / TCA** selected per scope (see `native-architecture-mapping.md`). `@Observable` (Swift 5.9+) is the default Model wrapper | MVVM (Now-in-Android style) for standard screens; MVI / Reducer for complex-state screens (form-heavy, real-time editor) |
| Async | `async/await`, `AsyncSequence`, structured concurrency, Approachable Concurrency (`@concurrent` for explicit background) | Coroutines + Flow; UI: `collectAsStateWithLifecycle()` mandatory |
| DI | swift-dependencies / Factory / manual composition root | Hilt (large / enterprise) or Koin (small-mid / KMP-friendly) |
| Navigation | `NavigationStack`, `NavigationSplitView`, Coordinator pattern. Never nest `NavigationSplitView` inside `NavigationStack` | **Navigation Compose 2.8+ type-safe** (Kotlin Serialization, `@Serializable` data class routes). String routes are legacy |
| Networking | URLSession + async/await (Alamofire optional); Apollo iOS for GraphQL with Persisted Queries | Ktor (KMP-friendly) or Retrofit + OkHttp; Apollo Kotlin for GraphQL with Persisted Queries |
| Persistence | **SwiftData** (iOS 17+, default for new) or Core Data (iOS 16- / advanced predicates / FRC); Keychain (`kSecAttrAccessControl` with biometry) for secrets | **Room 3** (`androidx.room3`, stable; KSP only, `SQLiteConnection`-based migrations, KMP) for new projects; Room 2.x is in maintenance mode — move an existing database to the latest 2.x first, then to `room3` + DataStore Preferences; Tink-encrypted DataStore + Android Keystore for secrets (`EncryptedSharedPreferences` is deprecated); Tink for encryption |
| Auth | **Passkeys (FIDO2) first** via `ASAuthorizationController` + Secure Enclave + Keychain; `ASWebAuthenticationSession` for OAuth/OIDC fallback; **Sign in with Apple** (default) or an equivalent login service when any third-party social login is offered | **Credential Manager (Passkey + Password + Sign in with Google)** first; AppAuth + Custom Tabs as OAuth/OIDC fallback for non-supported IdPs |
| Push | APNs (UNUserNotificationCenter) + Live Activities (ActivityKit) | FCM (Firebase Cloud Messaging) + Notification Channels (mandatory) |
| Deep links | Universal Links (AASA) + custom scheme fallback | App Links (assetlinks.json) + intent filters. Firebase Dynamic Links retired — use AASA/assetlinks directly |
| Biometrics | LocalAuthentication (Face ID / Touch ID) — for **re-auth**, not initial login | BiometricPrompt — for **re-auth**, not initial login |
| Widgets | WidgetKit + Control Center API (`ControlWidgetToggle`) | **Jetpack Glance** (Compose-runtime-based) recommended for new widgets |
| AI (on-device) | Foundation Models framework (~3B quantized + Private Cloud Compute fallback); App Intents + Apple Intelligence | ML Kit GenAI APIs + Gemini Nano (AICore-managed) |
| Adaptive | NavigationSplitView (iPad), Trifold/foldable; respect Window Size Classes | Compose Adaptive Layouts 1.2+; Window Size Classes (compact / medium / expanded / **large** / **extra-large**); foldable + trifold |
| Privacy | **`PrivacyInfo.xcprivacy`** with Required Reasons API declarations (mandatory, including 3rd-party SDKs) | **Data Safety form** in Play Console (covers all tracks, including Internal Testing) |
| Analytics | Configurable (Firebase / Amplitude / Segment) — verify Privacy Manifest provided | Configurable (same) — verify 16KB support |
| Build | Xcode + xcodebuild + Swift Package Manager (SDK floor → Critical Thresholds) | Gradle + Kotlin DSL + AGP; AGP 8.5.1+ and NDK r28+ give 16KB alignment by default |
| CI | Xcode Cloud / Fastlane / GitHub Actions | Gradle + Fastlane / GitHub Actions |
| Min-OS default | iOS 17+ (recommended); iOS 16+ (acceptable) | API 28 (Android 9)+ default; API 31+ if Material You / SplashScreen / Photo Picker mandatory |
| targetSdk (Android) | — | **36** (edge-to-edge enforced, predictive back default ON, large-screen resizability forced at sw 600dp+) |

## Critical Thresholds

| Decision | Threshold | Action |
|----------|-----------|--------|
| Parity verdict mix | If `Dropped` + `Deferred` > 30% of web features | Escalate to user — re-conceive scope before blueprint |
| Offline tier | T0 default; T1+ if any data is read offline; T2+ if writes happen offline; CRDT recommended for T2/T3 multi-device collaborative writes | Document tier per data domain; pick LWW vs CRDT vs server-reconciliation |
| Auth flow | Default = Passkeys (FIDO2) + token-in-Keychain / Credential Manager. Web cookie-only sessions require redesign | Never reuse cookies; design Sign in with Apple alongside any third-party login (App Store guideline 4.8) |
| State management | If web uses Redux/Zustand/Pinia/Vuex with > 10 stores | Decompose into per-feature ViewModels; cross-cut state in `AppState` env / DI only |
| Bundle / lazy routes | If web has > 20 lazy-loaded routes | Map to feature modules; plan dynamic feature delivery (Android) and on-demand resources (iOS) only when needed |
| Push / deep links | If web has email-magic-link, OG share, or push UI | Add APNs + FCM, Universal Links + App Links to MVP scope |
| Min-OS baseline iOS | iOS 17+ recommended (SwiftData / `@Observable` / latest Concurrency), iOS 16 acceptable, iOS 15- requires explicit justification | Older = more workarounds, no SwiftData |
| Min-OS baseline Android | API 28 (Android 9)+ default; API 31 (Android 12)+ if Material You / Splash Screen API / Photo Picker are required | Older = manual polyfills |
| targetSdk (Android) | **targetSdk 36** for new apps and updates since 2026-08-31 (Wear OS / Automotive 35; TV / XR 34) | Plan API 36 readiness (edge-to-edge enforced, predictive back default ON, large-screen resizability forced sw 600dp+) |
| Xcode / iOS SDK | iOS 26 SDK since 2026-04-28; **iOS 27 SDK or later and a deployment target of iOS 15+ from April 2027** | Roadmap must include Liquid Glass adoption or explicit decision to defer |
| 16KB page size (Android) | Any app with NDK code or NDK-using SDKs: Play blocks non-compliant updates from **2027-02-01** | Audit native libraries; reject SDKs without 16KB support |
| Phase count | 3-5 Strangler-Fig phases ideal; 7+ is suspicious | Re-cluster phases; long phase chains suffer accuracy decay |
| AI feature in scope | If app uses third-party AI (OpenAI/Anthropic/Google) | App Store 5.1.2(i) disclosure UI + Google Play AI Content Policy labeling required at MVP, not afterward |
| EU distribution | If app is sold in EU | EU Accessibility Act (EN 301 549 / WCAG 2.1 AA); DSA trader status declaration; DMA alternative-marketplace option |
| Children-targeted | If app targets < 18 users | Apple 5-tier age rating questionnaire; Declared Age Range API; parental controls; HealthKit / advertising restrictions |
| Fintech / Crypto | If app handles regulated financial activity | Per-country license proof (Apple 3.1.5(b)); KYC/AML; submission lead time +weeks/months; 36% APR cap on loans |
| Store policy blockers | Any feature flagged as policy risk | Resolve at blueprint, not at submission |
