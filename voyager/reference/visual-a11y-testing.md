# Visual Regression & Accessibility Testing

Purpose: Use this file when Voyager must verify screenshots, keyboard access, or automated accessibility rules. `toHaveScreenshot`, `@axe-core/playwright`, Percy, and Chromatic syntax is model-known.

## Visual Regression

- Choose the tier first: pixel, perceptual, or Visual AI (`2026-best-practices.md` § Visual-regression three-tier taxonomy).
- **Voyager + Vitrine boundary**: Voyager owns E2E visual regression (full-page). Vitrine + Chromatic owns component-level visual testing.
- Start from `maxDiffPixels: 100`, `threshold: 0.2`, and `animations: 'disabled'`. Tighten for logos and buttons.
- Wait for a specific ready state before capture, not for `networkidle`.

### Viewport Matrix

| Name | Size |
|------|------|
| mobile | 375 × 667 |
| tablet | 768 × 1024 |
| desktop | 1280 × 720 |
| wide | 1920 × 1080 |

## Accessibility

- Run axe-core on the initial state **and** on opened dialogs, menus, and error states.
- Default gate: zero `critical` and `serious` violations. Report `moderate` and `minor`.
- axe-core detects about 57% of WCAG issues (Deque). Pair it with Intelligent Guided Tests and a keyboard walk; never report "a11y covered" from automation alone.

| Check | Method |
|-------|--------|
| Keyboard reach, logical focus order, visible focus, no trap | `Tab` / `Shift+Tab` / `Enter` / `Escape` walk with `toBeFocused()` |
| Text resize to 200% and reflow at 320 CSS px | Viewport test plus screenshot |
| Color is not the only indicator | Visual check; CDP `Emulation.setEmulatedVisionDeficiency` (Chromium only) with types `protanopia`, `deuteranopia`, `tritanopia`, `achromatopsia` |
| Forced colors | Context option `forcedColors: 'active'` plus screenshot |

ARIA snapshot rules → `selector-accessibility-first.md` § ARIA Snapshots.
