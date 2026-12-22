# Ink Design Patterns

Purpose: Ink construction, library-selection, and integration contract. SVG element syntax, sprite markup, and CSS animation or gradient recipes are model-known.

## Library Or Custom

Check whether the project already ships an icon library before drawing. Match its grid, stroke width, caps, joins, and corner radius; never mix two outline families in one surface.

| Need | Use |
|------|-----|
| Product UI with no library yet | Lucide (24 grid, 2px stroke) or Heroicons (24 grid, 1.5px outline) |
| Weight, fill, grade, or optical size must vary at runtime | Material Symbols variable font |
| Icons from several sets behind one API | Iconify, with each source set's license checked |
| Brand-specific or illustrative asset | Custom SVG |

Check versions, icon counts, and licenses at the library's own site when they matter to the choice.

**Do not use glyph-based icon fonts** for new work; use SVG sprite or components. Material Symbols is the variable-font exception and needs the same accessible-name treatment as an SVG.

## Construction Contract

- `viewBox="0 0 24 24"` with 2px padding: a 20x20 active area unless the matched library differs.
- Strokes stay inside the padding boundary and align to whole pixels at the delivery size.
- Center optically, not geometrically.
- `currentColor` by default; more than one tunable color follows `reference/theme-tokens.md`.
- Duotone: secondary layer at `opacity="0.2"` of the same color.
- Filled and outline variants share one silhouette.
- `aria-label` or `aria-labelledby` only on an informative icon; the default is decorative (`reference/svg-accessibility.md`).

## Component Wrapper

A React/Vue wrapper accepts `size` (default 24), forwards the remaining SVG props, and takes an optional `label`. With `label` it renders `role="img"` and the name; without it, `aria-hidden="true"`. Do not default `label` to the icon's name: that announces decorative icons.

## Sprite

One hidden `<svg>` with a `<symbol id="icon-*" viewBox>` per icon, referenced through `<use href="#icon-*">`. Sprite-versus-inline choice and delivery traps: `reference/svg-optimization.md`.

## Effects

- Texture (`feTurbulence`), animated gradients, and scroll-driven drawing are decoration: ship a static fallback and gate motion with `prefers-reduced-motion` (`reference/svg-animation.md`).
- `view-transition-name` must be unique per page; a shared name on repeated icons skips the transition.
- CSS Paint API is progressive enhancement only.
