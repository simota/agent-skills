# Native Architecture Mapping (MAP phase)

Translate the web architecture surfaced in `web-analysis-checklist.md` into **two separate native architectures** — one for iOS, one for Android. The mapping is per-screen and per-feature. Never produce a single unified spec.

---

## Default Architectures

- **iOS — SwiftUI + MVVM-C.** Thin `@Observable` ViewModel per screen; Coordinators centralize navigation so deep links, programmatic flows, and modal sheets stay testable. Feature module = View + ViewModel + UseCase + Repository (protocol + impl).
- **Android — Jetpack Compose + MVVM.** One `StateFlow<UiState>` per screen, events out. Use MVI (`Reducer<UiState, Intent>`) only for screens with many discrete intents (complex forms, real-time editor).

Per-layer library defaults → `native-stack-defaults.md`.

---

## Per-Screen Mapping Template

For every web route, produce one row of this table. Treat the table as the canonical handoff to `Native`.

| Web route | Auth-gated | Render mode | iOS screen (SwiftUI View + VM + Coordinator entry) | Android screen (Composable + ViewModel + NavGraph entry) | Notes |
|-----------|-----------|-------------|-----|-----|-------|
| `/` | No | CSR | `HomeView` + `HomeViewModel` (root tab `Home`) | `HomeScreen` + `HomeViewModel` (start destination) | — |
| `/products/[id]` | No | SSR → CSR | `ProductDetailView` + `ProductDetailViewModel` (push from Home) | `ProductDetailScreen` + `ProductDetailViewModel` (nav arg `id: String`) | Image-heavy; pre-warm cache |
| `/cart` | Yes | CSR | `CartView` + `CartViewModel` (modal sheet) | `CartScreen` + `CartViewModel` (top-level destination) | Tab on Android, sheet on iOS — divergence intentional |
| `/checkout/*` | Yes | CSR | `CheckoutCoordinator` (multi-step flow) | `CheckoutGraph` (nested NavGraph) | IAP / Apple Pay / Google Pay branch |

> Divergence is fine. Document it. The web app's IA is not the source of truth — platform conventions are.

---

## Navigation Translation

| Web pattern | iOS pattern | Android pattern |
|-------------|-------------|-----------------|
| Top-level tabs (header nav) | `TabView` (3-5 tabs) | `NavigationBar` (Material 3, 3-5 destinations) |
| Sidebar / hamburger drawer | `NavigationSplitView` (iPad) / `Menu` button (iPhone) | `ModalNavigationDrawer` |
| Modal dialog | `.sheet` / `.fullScreenCover` | `ModalBottomSheet` / `Dialog` |
| URL as deep link | Universal Links (AASA) → router | App Links (assetlinks.json) → router |
| Persistent left nav (desktop) | `NavigationSplitView` columns (iPad/Mac) | Adaptive layout: `NavigationRail` (large screens) |
| Tabs that change URL | Tab + per-tab nested `NavigationStack` (each tab keeps its own stack) | Multiple top-level back stacks (Compose NavHost supports this) |
| Modal route (`/settings` opens over `/`) | `.sheet` or full-screen cover | Top-level destination or bottom sheet |

> **Anti-pattern:** Mapping a 5-level web breadcrumb directly to a 5-deep stack. Re-conceive as 1-2 levels max with content denormalization.

---

## State Management Translation

| Web pattern | iOS pattern | Android pattern |
|-------------|-------------|-----------------|
| Global Redux / Pinia store with > 10 slices | Per-feature ViewModels + a small `AppState` for cross-cut (auth, theme, network) | Per-feature ViewModels + `appState: StateFlow<AppState>` |
| Server-state cache (`react-query`) | Repository + actor-isolated cache + `AsyncSequence` | Repository + Flow + Room cache as source of truth |
| Optimistic UI | VM applies optimistic state → repository commits → rollback on failure | VM emits optimistic UiState → use case commits → rollback on failure |
| Cross-tab sync (`BroadcastChannel`) | N/A — not portable; use server push + local DB | N/A — same |
| URL-as-state | Decode at deep-link arrival, never as ongoing source | Decode at NavArgs, never ongoing |

> **Critical:** Do not port a 30-slice Redux store as one giant `AppState`. Decompose into feature ViewModels. Cross-cutting state (current user, theme, network) belongs in a small shared `AppState`.

---

## Module Decomposition

- iOS: SPM packages `AppCore`, `DesignSystem`, `Features/*` with the app target as composition root.
- Android: Gradle modules `:app`, `:core:*`, `:feature:*` with `:app` holding the DI graph.
- Mirror the web feature folders only when they map cleanly. If the web app is organized by route and the natural mobile organization is by feature domain, **regroup**. Architecture mapping is a re-conception, not a copy.
- Model repository cache tiers explicitly — **memory → disk → network** with TTLs. Web `react-query` defaults are reasonable starting values.

---

## OS Baseline Decision

Baselines → `native-stack-defaults.md`. Pick one at MAP phase, justify it from the survey (especially if web analytics show a long tail of older devices), and document the excluded-user percentage.

---

## MAP Output Skeleton

```markdown
# Native Architecture Map: <App Name>

## iOS Architecture
- Pattern: SwiftUI + MVVM-C
- Min iOS: 17 (default) / 16
- DI: …
- Module layout: …

## Android Architecture
- Pattern: Compose + MVVM (or MVI per screen)
- Min API: 28
- DI: Hilt
- Module layout: …

## Per-screen mapping
| Web route | iOS | Android | Notes |
| …         | …   | …       | …     |

## Navigation translation
- Tabs: …
- Modals: …
- Deep links: …

## State translation
- Global → per-feature VMs: …
- AppState (cross-cut): …
- Form state: …

## Data fetching
- iOS client: …
- Android client: …
- Cache tiers: memory / disk / network

## Concurrency
- iOS: Swift 6 strict
- Android: Coroutines + Flow

## OS baseline rationale
- iOS NN because …
- API NN because …
```

This map feeds `BLUEPRINT` and `HANDOFF`.
