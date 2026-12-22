# Android Material 3 (incl. Expressive)

Material 3 adoption contract for the Native skill. Token values, color roles, type scale, component tables and accessibility modifiers are model-known; confirm component APIs against <https://developer.android.com/jetpack/androidx/releases/compose-material3> and design rules against <https://m3.material.io/>.

## 1. Material 3 Expressive

### When to apply Expressive

- **New screens / new apps**: default to Expressive components from day 1.
- **Existing apps**: opt in per surface. Start with non-critical screens (settings, secondary tabs) to validate motion/shape adoption with users.
- **Branded / consumer apps**: strong fit for media, lifestyle, social, retail.
- **Enterprise / utility apps**: adopt conservatively — heavy motion can fatigue daily-use surfaces.

### Version and API status (Material 3 1.5.0 stable, 2026-11-18)

| API | Status |
|-----|--------|
| `ButtonGroup`, `HorizontalFloatingToolbar` / `VerticalFloatingToolbar`, `FlexibleBottomAppBar` | Stable |
| `SplitButton` | Stable; replaces the deprecated `SplitButtonLayout` |
| `LoadingIndicator`, `ContainedLoadingIndicator`, `PullToRefreshDefaults.LoadingIndicator` | Still experimental — needs the `@ExperimentalMaterial3ExpressiveApi` opt-in |
| `LocalMotionScheme` | Removed; read `MaterialTheme.motionScheme` |

On Material 3 1.4.x most of these are experimental or absent. Check the project's resolved version before choosing a component.

### Adoption checklist

- Compose BOM ≥ **2026.12.00** (Material 3 1.5.0, Adaptive 1.3.0); Kotlin **≥ 2.0.20** (Strong Skipping), Compose Compiler bundled with Kotlin.
- Use spring tokens via `MaterialTheme.motionScheme` (don't hard-code `tween(300)`).
- Migrate `BottomAppBar` → `FlexibleBottomAppBar` where height flexibility helps, or a floating toolbar for contextual actions.
- Replace indeterminate `CircularProgressIndicator` → `LoadingIndicator` where the experimental opt-in is acceptable to the project.
- Move contextual actions stuffed into the top app bar to a floating toolbar.

## 2. Native Rules

- **Touch target minimum: 48×48 dp**; WCAG AA contrast; honor `ANIMATOR_DURATION_SCALE == 0`.
- **Adaptive**: `NavigationSuiteScaffold` for top-level navigation, `ListDetailPaneScaffold` / `SupportingPaneScaffold` for multi-pane. Cover the Large (1200dp) and Extra-large (1600dp) width classes, not only the original three.
- **Dynamic Color** (API 31+) with a brand `ColorScheme` fallback; use a fixed scheme when brand is non-negotiable. Never hard-code `Color.White` / `Color.Black`.
- Use `InteractionSource` + `indication`; never hand-roll state opacity per component.
- Prefer tonal elevation over shadow on Surface, especially in dark mode.
- `AlertDialog` for blocking decisions only; haptics and sound are never decorative.
- Never gate core app entry on permission grants — soft pre-prompt + graceful degradation.
- Predictive back: `BackHandler` / `PredictiveBackHandler` / `OnBackPressedDispatcher`. **Never** `onBackPressed()` / `KEYCODE_BACK` — not invoked at targetSdk 36.
- `enableEdgeToEdge()` is mandatory under API 36.
- Copy goes to `Prose`; localization goes to `Polyglot`.

Navigation, stability and gate detail → `reference/modern-stack.md`, `reference/patterns.md`.

## 3. Scope

Native covers Android phone, tablet and foldable. Wear OS (`androidx.wear.compose.material3`), Android TV, Auto / Automotive OS, Flutter and `@material/web` are outside the default scope unless explicitly requested.
