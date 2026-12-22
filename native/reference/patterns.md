# Pure-Native Mobile Patterns (iOS Swift / Android Kotlin)

**Purpose:** Native's rules for navigation, state, offline, permissions and performance, plus the per-Recipe VERIFY gates. SwiftUI and Compose boilerplate is model-known.
**Read when:** Running the `swiftui`, `compose`, `offline` or `passkey` Recipe.

---

## Navigation Patterns

| Pattern | iOS | Android |
|---------|-----|---------|
| Top-level tabs (2-5) | `TabView` | `NavigationSuiteScaffold` |
| Linear push | `NavigationStack` + Coordinator-owned `NavigationPath` | Typed routes (`@Serializable`) |
| Modal | `.sheet`; `.fullScreenCover` only when truly full-screen | Dialog / bottom-sheet destination |
| Detail | Push on iPhone, `NavigationSplitView` on iPad | `ListDetailPaneScaffold` |
| Deep links | `reference/deeplink-routing.md` | `reference/deeplink-routing.md` |

Version notes and forbidden nesting → `modern-stack.md` § Navigation — `NavigationStack` (iOS 16+) and § Type-Safe Navigation (Navigation 2.8+).

---

## State Management Patterns

- One ViewModel per feature, dependencies injected through the initializer; it exposes read-only state (`private(set)` ‖ `StateFlow<UiState>`).
- Writes are optimistic with rollback to the captured previous value on failure.
- Cross-cutting state (auth, theme, network) goes through `@Environment` or a DI container. Do not pile 10+ slices into a global store.
- iOS isolation: keep `@MainActor` explicit only for targets not on default isolation, and do not blanket-annotate every type → `modern-stack.md` § Swift 6.2 Approachable Concurrency.
- Android stability: plain `List<T>` is the default → `modern-stack.md` § Stable Types & Strong Skipping Mode.

---

## Offline-First Patterns

| Tier | Scope | Mechanism |
|------|-------|-----------|
| T0 | Read cache | HTTP / response cache |
| T1 | Local persistence | SwiftData or Core Data ‖ Room + DataStore |
| T2 | Optimistic writes | Persisted write queue + retry |
| T3 | Full sync | CRDT or server reconciliation |

- The write queue is persisted on every change, serialized (an `actor` ‖ unique WorkManager work with `KEEP`), idempotent per write ID, and capped at 5 retries.
- Flush on network restore (`NWPathMonitor` ‖ `registerDefaultNetworkCallback` or a `CONNECTED` constraint) and on launch.
- Each domain states its tier and its conflict policy (LWW / CRDT / server reconciliation).

---

## Platform Adaptation

iOS / Android live in **separate codebases**. Follow each language's idioms. Where commonality is required, align the API contract / Design Tokens at a higher layer.

Liquid Glass policy → `reference/ios-hig.md` §1. Material 3 Expressive policy → `reference/android-material3.md`. Edge-to-edge and predictive back, both mandatory at `targetSdk 36` → `modern-stack.md` § Edge-to-Edge and § Predictive Back.

---

## Performance Patterns

### iOS

- For large datasets use `List` (cell recycling). `LazyVStack` retains cells and is 10×+ slower at the 1,000-item scale.
- `AsyncImage` has no cache. Use Kingfisher / Nuke / SDWebImageSwiftUI.
- Move heavy work off the main actor with `@concurrent`.

### Android — controlling Compose recomposition

- Always pass `key = { it.id }` to `LazyColumn` `items`.
- Lambdas inside `LazyListScope` are not in composable scope: wrap them with `remember(item.id) { ... }`.
- `derivedStateOf` to discretize scroll state.
- `@Immutable` on data classes holding unstable members; no reflexive `ImmutableList`.
- Coil 3 `AsyncImage` for images. Generate a Baseline Profile / Startup Profile.

---

## Permission Flow Pattern (soft pre-prompt)

Check status → authorized: proceed → denied: degrade and show an "open Settings" path (never re-prompt) → undetermined: custom soft pre-prompt with the reason → system request only after the user accepts it. Android 13+ needs runtime `POST_NOTIFICATIONS`.

---

## Passkey

- Passkey is the default for new sign-up; nudge in-flow after an OTP/password success. OAuth/OIDC only when an existing IdP requires it.
- `preferImmediatelyAvailableCredentials` for silent fallback; graceful fallback on unsupported devices.
- Platform APIs per OS version → `reference/boundaries.md` § Always and `modern-stack.md` defaults table. Server-side challenge and attestation review → `Crypt`.

---

## Testing Patterns

`Radar` owns unit/integration tests and `Voyager` owns E2E; Native hands over scenarios.

**Picking the Android snapshot tool** — all three render without a device; they differ in what they can capture:

- **Compose Preview Screenshot Testing** (Google) — lowest setup: move `@Preview`s into the `screenshotTest` source set, and `@Preview` parameters generate the variant matrix. Default choice for a Compose-only screen.
- **Paparazzi** (Cash App) — single-frame, View system + Compose. Choose for layout-level checks in unit-test CI.
- **Roborazzi** — multi-frame / interaction-driven, with hardware-accelerated rendering. Choose when elevation shadows or clip-to-bounds content render incorrectly under the others, or when the capture must span an interaction.
- **ComposablePreviewScanner** — auto-generates screenshot tests from existing `@Preview`s for whichever of the above is already adopted.

The snapshot layer doubles as the render substrate for agent-driven visual iteration — see `reference/agent-visual-loop.md` §5.

---

## SwiftUI VERIFY Gate (`swiftui` Recipe)

Before handing a SwiftUI feature to `Radar`/`Guardian`, confirm each — the recipe-specific check the SKILL's "strict data-race safety" contract requires:

- [ ] **Builds under Swift 6 mode / `-strict-concurrency=complete`** with zero data-race warnings (new Xcode 26+ projects default to this; legacy targets opt in per `modern-stack.md` § Approachable Concurrency).
- [ ] **No main-thread blocking** — heavy decode/IO is `@concurrent` or behind an `actor`/`async` repository; the `@MainActor` ViewModel only mutates UI state.
- [ ] **Cross-actor types are `Sendable`** — model/DTO types crossing the actor boundary conform; no `@unchecked Sendable` without a documented invariant.
- [ ] **No retain cycles** — coordinator/closure captures use `[weak self]`; `_printChanges()` and other debug-only calls removed.
- [ ] **Large lists use `List`** (cell recycling), not `LazyVStack`, at 1,000+ items; `AsyncImage` replaced with a caching loader (Kingfisher/Nuke).
- [ ] **Liquid Glass is chrome-only** — `.glassEffect()` on NavigationBar/TabBar/Toolbar/Sheet/Popover, never content (SKILL Liquid Glass scope); iOS 17/18 fallback path verified.
- [ ] **`#Preview` present** for each new View, and it compiles (preview crashes are a real regression).
- [ ] **SwiftData/Core Data uses a day-one `VersionedSchema`** so the first migration is not a breaking reset.

---

## Compose VERIFY Gate (`compose` Recipe)

Before handing a Compose feature to `Radar`/`Guardian`, confirm each:

- [ ] **`collectAsStateWithLifecycle()`** for every `StateFlow` collection (not `collectAsState()`) — stops collection across Lifecycle changes.
- [ ] **`key = { it.id }`** on every `LazyColumn`/`LazyRow`/`LazyVerticalGrid` `items`.
- [ ] **Stability is measured, not assumed** — Strong Skipping is on; collections pass as `List<T>` by reference unless a Compose Compiler Report flagged a real recomposition; no reflexive `ImmutableList` wrapping (`modern-stack.md` § Strong Skipping).
- [ ] **No deprecated M3 components** — `BottomAppBar` → `FloatingToolbar`, indeterminate `CircularProgressIndicator` → `LoadingIndicator` where its experimental opt-in is accepted (`android-material3.md` §1).
- [ ] **Edge-to-edge + predictive back wired** — `enableEdgeToEdge()` at `MainActivity` and `PredictiveBackHandler`/`OnBackPressedDispatcher`; both are enforced at `targetSdk 36` (`modern-stack.md` § Edge-to-Edge / § Predictive Back).
- [ ] **16KB-page-size compliant** — `useLegacyPackaging = false`, every NDK/native dep rebuilt (Google Play blocks non-compliant updates from 2027-02-01; AGP 8.5.1+/NDK r28+).
- [ ] **Type-safe Navigation** — `@Serializable` destinations + `toRoute()` (Navigation 2.8+), no string routes.
- [ ] **Baseline Profile generated** (40-50% startup win) for any release build; no unstable lambdas in `Lazy*` scopes (stabilize via `remember`).

---

## Team Working Principles

Two codebases, one product owner running per-screen parity reviews. Adopt Liquid Glass / M3 Expressive early — deferring adoption compounds into layout-regression retrofits later. (Reinforces `SKILL.md` § Workflow and § Boundaries; not new rules.)
