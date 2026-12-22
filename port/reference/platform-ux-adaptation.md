# Platform UX Adaptation

Translate web UX into Apple HIG (iOS) and Material Design 3 (Android). The two are different in philosophy — accept divergence as a feature, not a bug.

Component **naming** translation (Web ↔ HIG ↔ Material 3 / Compose terms) → `ui-terminology-matrix.md`. This file covers **behavior** adaptation.

---

## Core Principle

> Web designers think in pages and breakpoints. iOS thinks in flows and gestures. Android thinks in screens and shared transitions. **Never ship the same UI on both with only color adjustments.**

---

## iOS Constraints

- **Liquid Glass** is applied by default to native UI components when built with the iOS 26 SDK or later, regardless of the deployment target. Verify navigation bars / tab bars / toolbars / sheets visually on current iOS *and* legacy deployment targets. Document any deviation explicitly. iOS 27 lets the user set glass opacity system-wide, so test both extremes.
- The tab bar shrinks during scroll and expands when scrolling stops. Plan for this in tab-heavy designs.
- Icons need light / dark / tinted / clear variants (Icon Composer).
- Native uplift surfaces to evaluate: Control Center controls (`ControlWidgetToggle`), Live Activities + Dynamic Island (max 8h active + 4h stale, payload ~4KB, no advertising copy), App Intents (`opensAppWhenRun = false` for "answer without opening the app"), Foundation Models (on-device LLM).

## Android Constraints

- **Edge-to-edge (targetSdk 36)**: no opt-out. Design every screen with `WindowInsets` from day 1.
- **Predictive back (targetSdk 36)**: default ON; `onBackPressed()` is no longer dispatched. Use `OnBackPressedDispatcher` / `BackHandler`. Plan back-stack semantics carefully when porting from web's history-stack model.
- **Forced resizability (targetSdk 36, sw ≥ 600dp)**: `screenOrientation`, `resizableActivity`, aspect-ratio limits, and `setRequestedOrientation()` are ignored. Exceptions: games, screens < sw 600dp, user override. The temporary opt-out `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` ends at API 37.
- **Material 3 Expressive**: use `DockedToolbar` / `FloatingToolbar` instead of the deprecated `BottomAppBar`, and official components (`PullToRefreshBox`, Carousel) instead of ad-hoc ones.
- **Dynamic Color** needs API 31+; feature-detect it. Hard-coded colors are forbidden — use `MaterialTheme.colorScheme`.
- **Glance** for new widgets; direct RemoteViews is legacy.
- **Photo Picker** by default. Holding `READ_MEDIA_IMAGES` / `READ_MEDIA_VIDEO` for non-essential reasons is out of policy.

## Both Platforms

- Credentials use the system UI (Passkey / Credential Manager), not custom auth screens. See `data-and-auth-porting.md`.
- **AI disclosure UI**: explicit consent naming the third-party AI provider before any user data leaves the device. Plan this flow at MVP, not post-MVP.
- **Never** request permissions on app launch. Trigger contextually, with a custom rationale screen before the system dialog.
- Dark mode ships on both platforms if the web product has it.
- Motion respects Reduce Motion / Animator scale. Type uses the platform's semantic scale (Dynamic Type / `fontScale`), never the web's literal px stack.
- Password fields carry `textContentType` / Autofill hints so password managers populate.
- A11y is designed at blueprint, not retrofitted. Document `accessibilityLabel` / `contentDescription` per component in the design handoff.
- SF Symbols on iOS by default; custom icons require justification.

---

## Web → Native Divergences

| Web pattern | iOS | Android |
|-------------|-----|---------|
| Top-level nav | Tab bar (3-5 tabs), pushes ≤ 3 levels comfortable | Navigation bar (3-5 destinations); deeper back stack is fine |
| Primary action button | Toolbar action — FAB is not idiomatic | FAB when appropriate |
| Hover state / tooltip | Long-press or "i" button; mobile has no hover | Long-press tooltip |
| Centered modal | Sheet, or Alert for blocking decisions | ModalBottomSheet or Dialog |
| Toast | Sparingly; status banner | Snackbar |
| Sidebar nav | iPad split view; iPhone tab bar | Drawer / rail, or bottom nav |
| Breadcrumb | Avoid; collapse to push stack | Avoid; collapse to push stack |
| Offline banner | Top inset banner with retry | Snackbar with retry, or persistent top banner |

OS baselines → `native-stack-defaults.md`. Document the choice and the excluded-user percentage from web analytics.

---

## Output Skeleton

```markdown
# Platform UX Adaptation Plan: <App Name>

## Navigation
- iOS top-level: TabView with N tabs ([list])
- Android top-level: NavigationBar with N destinations ([list])
- Modal patterns: …
- Deep-link routing: …

## Gestures
- Pull-to-refresh: ✓ on N screens
- Swipe-to-action: ✓ on M lists
- Long-press menus: …

## Type & Color
- Type scale: HIG default / Material 3 default
- Dark mode: ✓
- Dynamic Color (Android): ✓ / ✗
- Custom font: …

## Motion
- Default curves: …
- Reduce Motion respect: ✓

## A11y
- VoiceOver labels: documented per component
- TalkBack labels: documented per component
- Min contrast: WCAG AA

## Permissions
- Pre-prompt rationale screens: [list]
- Permissions requested: [list with timing]

## OS baselines
- iOS NN (excludes ~X% of users)
- API NN (excludes ~Y% of users)

## Web→Native UX deltas
- [list of deliberate divergences with rationale]
```

This plan is consumed by `Native` (implementation) and `Vision`/`Muse` (design system tuning).
