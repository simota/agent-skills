# Modern Native Stack Reference (2026)

**Purpose:** Native's stack policy for pure-native iOS Swift + Android Kotlin: defaults, version floors, and the points where Native departs from common advice. Framework syntax is model-known.
**Read when:** Setting up a new project, modernizing an existing one, or deciding on `@Observable` / Swift 6 concurrency / Compose Strong Skipping / type-safe navigation / Liquid Glass / Material 3 Expressive adoption.

The project's installed toolchain wins over any version here (`SKILL.md` § Core Contract). Current releases on 2026-12-22: Xcode 27.1 with Swift 6.4, Kotlin 2.5.0, Compose BOM 2026.12.00, Material 3 1.5.0.

> Out of scope: React Native, Flutter, Kotlin Multiplatform, Compose Multiplatform.

---

## iOS

### Observation framework — `@Observable`

- Default over `ObservableObject + @Published` from iOS 17.
- Declare `@State private var model = MyModel()` **once at the owning View**; a child that re-declares it with `@State` re-initializes it.
- `@Environment(MyModel.self)` traps when the object is missing; read it as `MyModel?` where injection is optional.
- `@ObservationIgnored` on caches, tokens, and other properties not tied to View updates.

### Swift 6.2 Approachable Concurrency

New Xcode 26+ projects default to MainActor isolation, and non-isolated async functions inherit the caller's isolation: a function called from `@MainActor` stays on the main actor unless opted out.

| Pattern | Use |
|---------|-----|
| (default `@MainActor`) | UI-driven ViewModel / Repository |
| `@concurrent` | CPU-bound work that must leave the caller's actor |
| `nonisolated` | Pure helper that does not touch shared state |
| `actor` | Shared mutable state |
| `Sendable` | Types crossing actor boundaries |

Existing projects opt in per target (`SWIFT_DEFAULT_ACTOR_ISOLATION = MainActor`, or `.defaultIsolation(MainActor.self)` in `Package.swift`) and raise `SWIFT_STRICT_CONCURRENCY` from `targeted → complete` per module. Re-run the migrator before hand-fixing each error.

### SwiftData vs Core Data selection

| Condition | Choice |
|-----------|--------|
| iOS 17+ only / SwiftUI-centric / new project | **SwiftData** |
| iOS 16 support required | Core Data |
| `NSCompoundPredicate` / `NSFetchedResultsController` / advanced migration | Core Data |
| Large-scale data / strict performance requirements | Core Data |
| Migrating an existing Core Data store with custom mappings | Core Data — migrating to SwiftData is high-cost |

Production traps: optional transformable values only migrate cleanly when the default is `nil`; with CloudKit sync, run an end-to-end migration drill on a representative store before committing.

### Navigation — `NavigationStack` (iOS 16+)

Coordinator-owned `NavigationPath` with a `Hashable` route enum. **Forbidden:** `NavigationSplitView` inside a `NavigationStack`; the split view belongs at the top, with the stack nested inside it.

### Liquid Glass (iOS 26 and later)

- Default when built with the iOS 26 SDK or later; standard bars adopt it on recompile. Verify legibility.
- The `UIDesignRequiresCompatibility` opt-out is ignored when building for iOS 27 or later, so the April 2027 SDK floor ends it for every App Store upload.
- iOS 17 / 18 deployment targets use standard SwiftUI materials; do not carry transparency-dependent designs back to them.
- Placement rules and icon variants → `reference/ios-hig.md` §1.

### New surfaces on iOS 18 / iOS 26

- **Live Activities**: max 8h active + 4h stale / payload ~4KB / APNs `apns-priority` 5 recommended. Advertising / marketing copy is forbidden.
- **App Intents**: `openAppWhenRun = false` for "answer without opening the app" UX.
- **Foundation Models**: gate on runtime availability, not only OS version. For larger context, frontier reasoning or server-side tools, the same `LanguageModelSession` API can drive Claude via `ClaudeForFoundationModels` → `reference/claude-foundation-models.md`.

---

## Android

### Type-Safe Navigation (Navigation 2.8+)

`@Serializable` destinations with `toRoute()`; hand-written string routes are legacy. Navigation 3 is stable (1.2.2) and gives the app the back stack directly; adopt it for new apps or when the project already uses it, not as a side effect of a feature.

### Stable Types & Strong Skipping Mode

- Strong Skipping does NOT change a type's stability — `List`, `Set`, `Map` remain unstable. The **runtime** compares unstable parameters by reference (`===`) and skips when the same instance is passed.
- `ImmutableList` / `PersistentList` compare with `equals()`, which is `O(N)`; for large feeds that plus the conversion can be net-negative.
- Pass `List<T>` straight from the data source. Reach for `ImmutableList` only when (a) a Compose Compiler Report shows a measured recomposition problem, AND (b) the producer can hand back the same instance when nothing changed.
- `@Immutable` on data classes that look stable but contain unstable types; reuse the previous instance when nothing changed.

### State and Architecture

- `collectAsStateWithLifecycle()` is mandatory. `StateFlow` for UI state; `SharedFlow(replay = 0)` for one-shot events.
- MVVM with a single `UiState` by default; MVI / reducer for forms and real-time editing. Do not hold Compose state in the ViewModel.
- DI: Hilt for large / multi-module projects, Koin for small to medium.

### Material 3 Expressive

Adoption policy, version floor and per-API stability → `reference/android-material3.md`.

### Edge-to-Edge (enforced at API 36)

`enableEdgeToEdge()` is mandatory at targetSdk 36; `R.attr#windowOptOutEdgeToEdgeEnforcement` is deprecated and inert. Each screen handles insets.

### Predictive Back (default ON at API 36)

`onBackPressed()` is no longer dispatched. Use `OnBackPressedDispatcher` (Activity) or Compose `BackHandler` / `PredictiveBackHandler`.

### Foreground Service Types (Android 14+)

Declare the type and its matching permission. On API 35+, `dataSync` / `mediaProcessing` are capped at **6 hours per 24 hours**. Starting a foreground service from the background is forbidden in principle since API 31.

### Persistence

Room 2.8+ and DataStore; SharedPreferences is legacy. Sensitive data → Tink-encrypted DataStore + Android Keystore (`EncryptedSharedPreferences` is deprecated — do not use). New widgets use Jetpack Glance.

---

## OS version / performance baseline

### iOS

| Item | Value |
|------|-------|
| Minimum iOS | **17** default / 16 acceptable / 26+ if Liquid Glass / Foundation Models. App Store Connect rejects deployment targets below iOS 13, rising to iOS 15 in April 2027 |
| Upload SDK | Xcode 26 + iOS 26 SDK since 2026-04-28; **iOS 27 SDK from April 2027** ([Apple](https://developer.apple.com/news/?id=k1mtkt1k)) |
| Cold-start target | < 500 ms (flagship) / < 2 s (mid-range) |
| Crash-free sessions | ≥ 99.85% |

### Android

| Item | Value |
|------|-------|
| Minimum API | **API 28** default / API 31+ if Material You |
| targetSdk | **36** for new apps and updates since 2026-08-31 (the extension ended 2026-11-01); existing apps need 35 to stay visible to new users on newer Android. Wear OS and Automotive 35, TV and XR 34 ([Google](https://developer.android.com/google/play/requirements/target-sdk)) |
| 16KB page size | Required since 2025-11-01; non-compliant updates blocked from 2027-02-01. AGP 8.5.1+ / NDK r28+, `useLegacyPackaging = false`, rebuild every NDK dependency |
| Cold-start target | < 500 ms / Vitals threshold 5s |
| Baseline Profile | Generate for every release build |

---

## Library quick reference

| Use | iOS | Android |
|-----|-----|---------|
| HTTP | URLSession + async/await | Retrofit + OkHttp (or Ktor) |
| GraphQL | Apollo iOS | Apollo Kotlin |
| Image | Kingfisher / Nuke / SDWebImageSwiftUI | Coil 3 |
| Logging | OSLog + os_signpost | Timber; OkHttp logging interceptor in debug only |
| Crash | Crashlytics / Sentry | Crashlytics / Sentry |
| Feature flags | LaunchDarkly / Unleash | LaunchDarkly / Unleash |

---

## Native Stack Defaults Quick-Reference Table

| Layer | iOS | Android |
|-------|-----|---------|
| Language | Swift 6 language mode, default MainActor isolation | Kotlin 2.4+ (K2) |
| UI | SwiftUI + **Liquid Glass** (`.glassEffect()` chrome only); standard materials on iOS 17/18 | Compose + **Material 3 Expressive**; Strong Skipping default |
| Architecture | MV / MVVM / MVVM-C / TCA; `@Observable` default | MVVM (Now-in-Android) / MVI for complex-state |
| Async | async/await + AsyncSequence + structured concurrency | Coroutines + Flow + `collectAsStateWithLifecycle()` (mandatory) |
| DI | swift-dependencies / Factory / manual composition root | Hilt or Koin |
| Navigation | `NavigationStack` + Coordinator; `NavigationSplitView` for iPad | Navigation Compose 2.8+ type-safe, or Navigation 3 |
| Persistence | **SwiftData** (`VersionedSchema` from day one) or Core Data; Keychain + Secure Enclave for secrets | **Room 2.8+** + DataStore; secrets via Tink-encrypted DataStore |
| Auth | **Passkeys first**: iOS 26 `ASAuthorizationAccountCreationProvider`; iOS 17/18 `ASAuthorizationController`; Sign in with Apple alongside third-party | **Credential Manager** (Passkey + Password + Sign-in-with-Google); ~15min biometric re-auth |
| Push | APNs + **Live Activities** | FCM + **Notification Channels** (mandatory) |
| Deep links | Universal Links (AASA) + scheme fallback | App Links (assetlinks.json); Firebase Dynamic Links retired |
| Biometrics | LocalAuthentication (re-auth only) | BiometricPrompt (re-auth only) |
| Widgets | WidgetKit + Control Center API | **Jetpack Glance** |
| AI (on-device) | **Foundation Models** | **ML Kit GenAI APIs** + Gemini Nano (AICore) |
| Privacy | **`PrivacyInfo.xcprivacy`** Required Reasons API (3rd-party SDKs since 2025-02-12) | **Data Safety form** (all tracks) |
