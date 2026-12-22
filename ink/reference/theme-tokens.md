# Theme & Token Reference

Purpose: Ship a single SVG asset that re-colors for light, dark, and brand themes without duplication. Use `currentColor` as the default; escalate to CSS custom properties when an icon needs more than one tunable color; coordinate multi-color tokens with Muse.

## Scope Boundary

- **ink `theme`**: `currentColor` strategy, CSS custom property injection into SVG paths, dark-mode variant authoring, multi-color icon token layering, sprite-symbol theme coordination.
- **Muse (elsewhere)**: the design-token source of truth — semantic names (`--icon-primary`, `--status-success`), palette scales, dark-mode mapping, cross-platform token output.
- **Palette (elsewhere)**: usability and contrast audit — flags when a chosen token pair fails WCAG.
- **Artisan (elsewhere)**: React/Vue theme provider that sets the CSS custom properties at runtime.

If the question is "what color value does `--icon-primary` resolve to?" → Muse. If it is "how does this SVG consume it?" → `theme`.

## Token Exchange

Exchange tokens as DTCG 2025.10 JSON (`.tokens` / `.tokens.json`, `application/design-tokens+json`). Check which token types the project's Style Dictionary or Tokens Studio version supports before relying on composite types.

## `currentColor` vs Hardcoded Fill

| Need | Approach |
|------|----------|
| Monochrome icon that follows text color | `fill="currentColor"` or `stroke="currentColor"` — parent sets `color:` |
| Two colors, both theme-dependent | CSS custom properties (`var(--icon-primary)`, `var(--icon-accent)`) |
| Brand-locked logo | Hardcoded hex — document that it is intentional |
| Decorative with gradient | `<linearGradient>` with stops bound to CSS vars |

Default every new icon to `currentColor` for fill or stroke. Only escalate when a second tunable color is needed.

## Workflow

1. **Count tunable colors** in the icon: 1 → `currentColor`; 2+ → CSS custom properties; 0 → hardcoded is fine.
2. **Name the tokens** with Muse's semantic vocabulary (`--icon-primary`, not `--blue-500`).
3. **Author** using inline SVG (external `.svg` via `<img>` cannot inherit CSS variables).
4. **Add dark-mode mapping** at the token layer, not the SVG layer.
5. **Test** by toggling `:root { color-scheme: light | dark }` and theme class.

## CSS Custom Property Injection

Always provide a fallback in `var(--x, fallback)` — guarantees the icon renders even outside the theme provider (e.g., in Storybook isolation or email).

## Dark-Mode Variants

Two routes:

- **A. Token level (preferred):** Muse owns the light/dark mapping and the SVG stays identical.
- **B. Media query in a `<style>` inside the SVG:** reaches an SVG loaded through `<img src>`, which cannot see page variables.

Route B only for icons shipped as portable standalone `.svg` files. Inside an app, always prefer route A.

## Multi-Color Icon Token Layering

Layer tokens by role, not hex:

| Layer | Token example | When |
|-------|--------------|------|
| Background | `--icon-bg` | Badge backdrop, filled shapes |
| Foreground | `--icon-fg` | Primary path, glyph |
| Accent | `--icon-accent` | Highlights, dots, state markers |
| Outline | `--icon-outline` | Border stroke distinct from fg |

Keep layer count ≤ 3 per icon. More than three color roles usually means the icon is an illustration — use `illustration` Recipe instead and lean on `<linearGradient>` plus tokens.

## Sprite-Theme Coordination

When an icon set ships as a `<symbol>` sprite and uses CSS variables, each `<use>` instance inherits the caller's context:

Avoid `fill="currentColor"` inside a `<symbol>` if the surrounding context toggles `color` for text — it will drift. Name a dedicated token.

## Anti-Patterns

- Hardcoding hex values in a generic UI icon — makes dark-mode support impossible without re-exporting.
- Inventing new token names inside the SVG that do not exist in Muse's token registry — breaks hand-off and theme consistency.
- Applying dark-mode via a second duplicate SVG file — doubles the bundle and drifts over time.
- Using `color-scheme: light dark` without also providing the variable mappings — the icon renders in an indeterminate state.
- Setting fill on the root `<svg>` when paths override it individually — unreachable style, confusing diff.
- Relying on `currentColor` for a multi-color icon — the second color will collide with text color.

## Handoff

**From Muse:** token names, semantic meaning, light/dark/high-contrast values, contrast-ratio target per pairing. Prefer **DTCG 2025.10** JSON format (`*.tokens.json`) for cross-tool exchange.
**To Artisan:** which CSS variables the component must set, default fallbacks, theme switching contract (class or `data-*`). Note Style Dictionary v5 + Tokens Studio output paths.
**To Palette:** color-pairing list for WCAG 1.4.11 non-text-contrast audit (≥ 3:1 for meaningful icons).
**To Vitrine:** light + dark + high-contrast story variants per icon so visual regression catches theme drift.
