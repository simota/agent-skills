# Modern CSS Baseline Status

Use this matrix to decide whether a CSS feature needs a fallback in generated code. Status as of 2026-12-22, from the `web-features` dataset ([webstatus.dev](https://webstatus.dev/)); re-check there before relying on a "Newly" or "Not Baseline" row.
- **Widely Available** = safe without fallback on modern projects
- **Newly Available** = works in latest browsers; include `@supports` guard for older audiences

## Feature Matrix

| Feature | Baseline Status | Safe Without Fallback? |
|---------|----------------|------------------------|
| CSS Subgrid | **Widely** (2026-03) | Yes |
| Container Queries (`@container`) | **Widely** (2025-08) | Yes |
| CSS Nesting | **Widely** (2026-06) | Yes |
| `:has()` selector | **Widely** (2026-06) | Yes |
| `color-mix()` | **Widely** (2025-11) | Yes |
| `light-dark()` | **Widely** (2026-11) | Yes |
| `text-wrap: balance` | **Widely** (2026-11) | Yes |
| `svh` / `lvh` / `dvh`, `@layer` | **Widely** | Yes |
| CSS Anchor Positioning | **Newly** (2026-12; Chrome 157 / Firefox 162 / Safari 27 for full support) | No — `@supports` plus a safe default placement |
| `@scope` | **Newly** (2026-03; Chrome 143 / Firefox 146 / Safari 26.4) | Yes (latest) |
| `@starting-style`, `transition-behavior` | **Newly** (2024-08) | Yes (latest) |
| `content-visibility` | **Newly** (2025-09) | Yes (latest) |
| View Transitions (single-doc) | **Newly** (2025-10; Firefox 144) | Yes (latest) |
| View Transitions (cross-doc) | **Newly** (2026-12; Chrome 126 / Firefox 162 / Safari 18.2) | Yes — unsupported engines navigate normally |
| Scroll-Driven Animations (`animation-timeline`) | **Newly** (2026-10; Chrome 115 / Firefox 159 / Safari 26) | Use `@supports` |
| `text-wrap: pretty` | Not Baseline (no Firefox) | Yes — degrades to normal wrapping |
| `interpolate-size` | Not Baseline (Chromium only) | No |
| CSS Grid Lanes (formerly Masonry) | Not Baseline (Safari 27.2 only) | No |

## Traps

- CSS Masonry is now **CSS Grid Lanes** (`display: grid-lanes` / `inline-grid-lanes`). Never emit `masonry` as a value.
- `position-try-fallbacks` needs Chrome 128 / Firefox 147 / Safari 26.

## Container Query Authoring Rules

- Prefer `@container` over `@media` for components reused across layout contexts (cards, widgets, sidebars).
- Use `container-type: inline-size` on wrappers; always assign `container-name` when nesting — unnamed queries match the nearest ancestor and cause subtle bugs.
- Avoid >3 levels of nested containment contexts (each adds browser evaluation overhead).
- Keep `@media` for page-level layout and user preferences (`prefers-color-scheme`, `prefers-reduced-motion`).
