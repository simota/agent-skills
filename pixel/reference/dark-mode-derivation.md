# Dark Mode Derivation

Reference for Pixel's `dark` recipe. Derive a dark-mode variant from a light-mode mockup. Semantic tokens, contrast preservation, and elevation via brightness — not solid black.

> All dark-mode values derived from a light mockup are LOW confidence. Designer review required before production.

---

## 1. Token Architecture (Semantic Layer)

### Three-tier system
1. **Primitive tokens**: raw colors (`--neutral-50` through `--neutral-950`, `--brand-500`, etc.)
2. **Semantic tokens**: role-based (`--color-bg`, `--color-fg`, `--color-surface-1`, etc.)
3. **Component tokens**: per-component (`--card-bg`, `--input-border`)

Dark mode swaps **semantic tokens only**, never primitives. Component tokens reference semantic tokens, so they auto-update.

### Standard semantic token set
```css
:root {
  /* Backgrounds */
  --color-bg: #ffffff;              /* page background */
  --color-surface-1: #fafafa;       /* card, panel */
  --color-surface-2: #f5f5f5;       /* nested card, input */
  --color-surface-3: #ebebeb;       /* deepest nested */
  --color-overlay: rgba(0,0,0,0.5); /* modal backdrop */

  /* Foregrounds */
  --color-fg: #1a1a1a;              /* primary text */
  --color-fg-muted: #555555;        /* secondary text */
  --color-fg-subtle: #888888;       /* tertiary, captions */
  --color-fg-on-brand: #ffffff;     /* text on brand color */

  /* Borders */
  --color-border: #e5e5e5;
  --color-border-strong: #cccccc;

  /* Brand & semantic */
  --color-brand: #4f46e5;
  --color-brand-hover: #4338ca;
  --color-success: #16a34a;
  --color-warning: #d97706;
  --color-danger: #dc2626;
  --color-info: #0284c7;

  /* Elevation (shadows) */
  --shadow-1: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-2: 0 4px 6px rgba(0,0,0,0.07);
  --shadow-3: 0 10px 15px rgba(0,0,0,0.10);
}

[data-theme="dark"] {
  --color-bg: #0d0d12;              /* never #000 */
  --color-surface-1: #16161c;
  --color-surface-2: #1f1f28;
  --color-surface-3: #2a2a36;
  --color-overlay: rgba(0,0,0,0.7);

  --color-fg: #f5f5f7;              /* never #fff */
  --color-fg-muted: #b0b0bb;
  --color-fg-subtle: #7d7d8a;
  --color-fg-on-brand: #ffffff;

  --color-border: #2e2e3a;
  --color-border-strong: #45455a;

  --color-brand: #6366f1;            /* lighten for contrast */
  --color-brand-hover: #818cf8;
  --color-success: #4ade80;
  --color-warning: #fbbf24;
  --color-danger: #f87171;
  --color-info: #38bdf8;

  /* Elevation: lighten background, not darker shadows */
  --shadow-1: 0 1px 2px rgba(0,0,0,0.5);
  --shadow-2: 0 4px 6px rgba(0,0,0,0.6);
  --shadow-3: 0 10px 15px rgba(0,0,0,0.7);
}
```

---

## 2. Base Colors

Never use pure `#000` for the background or pure `#fff` for text: surface elevation disappears on `#000`. Base range `#0d0d12` to `#1a1a24` with a slight blue/violet tint; text `#f5f5f7`. Shadows need opacity `0.5-0.7` to register on a dark base.

---

## 3. Elevation via Brightness (Not Shadow)

In light mode: lower z = lower brightness (subtle shadow).
In dark mode: **higher z = higher brightness** (Material 3 elevation principle).

| Z-level | Light mode | Dark mode |
|---|---|---|
| 0 (page) | `#fff` | `#0d0d12` |
| 1 (card) | `#fff` + shadow-1 | `#16161c` (lighter than bg) |
| 2 (raised) | `#fff` + shadow-2 | `#1f1f28` |
| 3 (modal) | `#fff` + shadow-3 | `#2a2a36` + shadow |

Shadows still exist in dark mode but are darker (negative space) — main depth cue is the brightness step.

---

## 4. Contrast Preservation (WCAG)

### Requirements
- **WCAG AA Normal text**: ≥ 4.5:1
- **WCAG AA Large text** (≥ 18pt or 14pt bold): ≥ 3:1
- **WCAG AA Non-text** (UI components, icons): ≥ 3:1
- **WCAG AAA Normal text**: ≥ 7:1 (recommended for body)

### Brand color adjustment

Lighten the brand color 1-2 shades for dark (for example `#4f46e5` -> `#6366f1`), then re-check hover, focus, and active states, not only the resting state. Run axe-core `color-contrast` on the rendered page.

---

## 5. Image & Media Handling

- Photographs: leave untouched; `filter: brightness(0.85)` only when glaring. Never `filter: invert()`.
- Logos: supply light and dark files, or a `currentColor` SVG.
- Icons: `currentColor` SVG.
- Code blocks: dark theme always, or theme-matched.

---

## 6. System Toggle Pattern

Ship both paths: `@media (prefers-color-scheme: dark)` scoped to `:root:not([data-theme="light"])`, and an explicit `[data-theme="dark"]` that overrides the system choice. Set `color-scheme` per theme so native controls follow, persist the choice in `localStorage`, and apply it in an inline script before first paint.

---

## 7. Decision Walkthrough Template

```
Source mockup: light mode (assumed)
Derivation source: light tokens

Token tier check:
  □ Semantic tokens defined (--color-bg, --color-fg, etc.)
  □ Component tokens reference semantic (not primitives)
  □ Primitive scale extends to dark range

Dark palette generation:
  Background: ____ (never #000)
  Surface 1-3 progression (lightening): ____ → ____ → ____
  Foreground: ____ (never #fff)
  Brand: ____ (lightened from light variant by ___ shades)

Contrast validation:
  □ All body text ≥ 4.5:1 AA
  □ All large text ≥ 3:1 AA
  □ All UI components ≥ 3:1 AA
  □ axe-core check passes

System integration:
  □ prefers-color-scheme media query
  □ [data-theme="dark"] manual override
  □ color-scheme CSS property set
  □ Pre-paint inline script (no FOUC)
  □ localStorage persistence

Asset handling:
  □ Logo: light + dark variants OR currentColor SVG
  □ Icons: currentColor SVG
  □ Photos: untouched (or minimal brightness filter)
  □ Code blocks: dark theme always or theme-matched

Designer review request:
  □ Surface progression brightness steps
  □ Brand color lightening
  □ Border visibility
  □ Hover/focus states in dark
```
