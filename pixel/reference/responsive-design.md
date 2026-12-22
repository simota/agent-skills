# Responsive Design

**Purpose:** Canonical reference for Pixel's `responsive` recipe. Covers (a) mobile-first conversion patterns when reproducing a desktop mockup as multi-breakpoint HTML/CSS, and (b) derivation methodology when the mockup shows only a single viewport.
**Read when:** You need to convert a static mockup into responsive HTML/CSS, or derive breakpoint behavior from a single-viewport mockup.

> Derivation is inference, not extraction. Every breakpoint, fluid value, and reflow rule produced from a single mockup must be marked `/* LOW: derived from <source>, verify */` (or MEDIUM if conventional).

## Contents
- Breakpoint System (resolved canonical set)
- Mobile-First Philosophy
- Breakpoint Estimation from Content
- Fluid Typography (clamp)
- Derivation Methodology (mockup → breakpoint rules)
- Section Reflow Patterns
- Container Queries vs Media Queries
- Decision Walkthrough Template

---

## Breakpoint System

> Media-query targets are the Tailwind defaults below. 1440 / 1920 are verification widths only, never media-query targets.

### Canonical breakpoints

| Name | Min width | Tailwind | CSS (`em` / `rem`) | Typical device | Confidence |
|------|-----------|----------|--------------------|----------------|------------|
| Mobile (base) | 0 | (default) | Default styles | Phones | HIGH (convention) |
| Small | 640px | `sm:` | `@media (min-width: 40rem)` | Large phones / small tablets portrait | MEDIUM |
| Medium | 768px | `md:` | `@media (min-width: 48rem)` | Tablets | MEDIUM |
| Large | 1024px | `lg:` | `@media (min-width: 64rem)` | Laptops, small desktops | MEDIUM |
| XL | 1280px | `xl:` | `@media (min-width: 80rem)` | Standard desktops | HIGH (if mockup ~1280–1440px) |
| 2XL | 1536px | `2xl:` | `@media (min-width: 96rem)` | Wide monitors | LOW |

### Container max-widths (suggested)

| Breakpoint | Container max | Rationale |
|------------|---------------|-----------|
| Mobile | `100% - 32px` | Edge padding |
| 640 | 600px | Read-line ~65ch |
| 768 | 720px | 2-col grid comfortable |
| 1024 | 960px | 3-col grid |
| 1280 | 1200px | 4-col / standard hero |
| 1536 | 1440px | Wide hero / dashboard |

Use these unless the mockup explicitly demands custom breakpoints (e.g., dashboard with sidebar at 1180px).

### Verification widths

Test at: `320 / 375 / 640 / 768 / 1024 / 1280 / 1440 / 1920`. The legacy 1440 / 1920 widths remain useful as sanity checks even though they are not active media-query targets.

---

## Mobile-First Philosophy

When a mockup shows only a desktop viewport:
1. **Build mobile layout first** — single column, stacked elements.
2. **Add complexity at breakpoints** — multi-column, larger spacing, bigger type.
3. **Document assumptions** — since the mobile view is not in the mockup, all mobile decisions are MEDIUM confidence at best.

### Touch-first adjustments
- Buttons / interactive controls → minimum 44×44px recommended (WCAG 2.2 AA requires 24×24px).
- Form inputs → ≥ 44px height + 16px font (prevents iOS auto-zoom).
- Tap targets ≥ 8px spacing.
- Hover-only effects → provide tap-or-focus equivalents.

---

## Breakpoint Estimation from Content

When the mockup doesn't specify breakpoints, infer them from layout density:

| Content Pattern | Likely Break | Reason |
|-----------------|--------------|--------|
| 3-column grid | ~768px → 1 col, ~1024px → 3 col | 3 cols too narrow below 1024px |
| 4-column grid | ~640px → 1 col, ~768px → 2 col, ~1024px → 4 col | Needs progressive build-up |
| Side-by-side text+image | ~768px → stack | Text becomes too narrow below |
| Pricing cards (3) | ~768px → stack, ~1024px → 3 | Cards need ~300px minimum |
| Navigation | ~768px → hamburger | Standard mobile nav pattern |
| Sidebar + content | ~1024px → side-by-side | Below this, sidebar collapsed/below content |

---

## Fluid Typography (clamp)

### Quick scale (8-step type system)
```css
:root {
  --fs-xs:   clamp(0.75rem, 0.71rem + 0.18vw, 0.875rem);  /* 12-14 */
  --fs-sm:   clamp(0.875rem, 0.84rem + 0.18vw, 1rem);     /* 14-16 */
  --fs-base: clamp(1rem, 0.96rem + 0.18vw, 1.125rem);     /* 16-18 */
  --fs-lg:   clamp(1.125rem, 1.07rem + 0.27vw, 1.25rem);  /* 18-20 */
  --fs-xl:   clamp(1.25rem, 1.16rem + 0.45vw, 1.5rem);    /* 20-24 */
  --fs-2xl:  clamp(1.5rem, 1.34rem + 0.80vw, 2rem);       /* 24-32 */
  --fs-3xl:  clamp(2rem, 1.71rem + 1.43vw, 3rem);         /* 32-48 */
  --fs-4xl:  clamp(2.5rem, 2.05rem + 2.23vw, 4rem);       /* 40-64 */
}
```

### Fluid spacing
```css
:root {
  --space-section: clamp(3rem, 2.4rem + 3vw, 6rem);     /* 48-96 */
  --space-block:   clamp(1.5rem, 1.2rem + 1.5vw, 3rem); /* 24-48 */
  --gap-grid:      clamp(1rem, 0.8rem + 1vw, 2rem);     /* 16-32 */
}
```

### Breakpoint-step typography (alternative)

Use when you want full designer control rather than smooth interpolation:

| Element | Mobile | Medium | Large | Method |
|---------|--------|--------|-------|--------|
| Hero h1 | 2rem | 2.5rem | 3rem+ | Breakpoint steps |
| Section h2 | 1.5rem | 1.75rem | 2.25rem | Breakpoint steps |
| Body | 1rem | 1rem | 1rem | Fixed |
| Small | 0.875rem | 0.875rem | 0.875rem | Fixed |

**Note**: Clamp values are MEDIUM confidence when derived from a single-viewport mockup. Document the assumed mobile minimum.

---

## Derivation Methodology

When the mockup shows only one viewport (typically desktop), follow this derivation procedure:

1. **Identify the source viewport.** From the mockup canvas size (e.g., 1440 × 900), assume this represents the Large or XL breakpoint.
2. **Mark all derived values LOW confidence.** Every breakpoint, fluid range, and reflow rule needs `/* LOW: derived from <source>, verify */` so reviewers can see what is inferred vs. measured.
3. **Apply mobile-first reflow rules** (see Section Reflow Patterns below) to determine the mobile structure from the desktop layout.
4. **Choose a typography strategy**: 8-step fluid `clamp` (default for marketing/LP) vs. breakpoint-step (default for dashboards / dense data).
5. **Choose spacing strategy**: fluid tokens vs. static `rem` with `@media` overrides. Fluid wins for prose-heavy pages; static wins for grid-heavy dashboards.
6. **Decide media query vs. container query per component** (see decision table below).
7. **Hand off with a Decision Walkthrough** (template at the bottom of this file) so the designer can confirm or override every derived rule.

---

## Section Reflow Patterns

| Desktop | Mobile reflow |
|---------|---------------|
| Horizontal nav | Hamburger menu + drawer |
| 3-column hero (image + text + form) | Stack: text → image → form |
| Sidebar + content | Content full-width, sidebar collapsed/below |
| Multi-column footer | Stacked sections, accordion if dense |
| Inline form fields | Stacked fields, full-width inputs |
| Hover-revealed nav | Tap-toggle dropdown |

- Featured pricing card: drop `transform: scale()` below the multi-column breakpoint.
- Full-screen hero: `100svh` / `100dvh`, never bare `100vh`.
- Prefer restructuring over `display: none` when the content matters for SEO or a11y.

---

## Container Queries vs Media Queries

| Use case | Choose | Why |
|----------|--------|-----|
| Page-level layout (header / sidebar / footer) | `@media` | Tied to viewport |
| Component used in multiple slots (card, sidebar widget) | `@container` | Responds to parent width |
| User preferences (`prefers-color-scheme`, `prefers-reduced-motion`) | `@media` | Only available there |
| Print | `@media print` | Only available there |
| Modal / dialog responsive content | `@container` | Modal width varies by trigger |

### When NOT to use container queries
- Page-level layout that depends on viewport.
- More than 3 levels of nested containers (browser overhead).
- When an unnamed query would match the wrong ancestor — always assign `container-name`.

---

## Decision Walkthrough Template

```
Mockup viewport: ___ x ___
Assumed source breakpoint: □ Large (1024+) □ XL (1280+) □ 2XL (1536+)

Implied derived breakpoints (LOW confidence):
  Mobile:   0-639
  Small:    640-767
  Medium:   768-1023
  Large:    1024-1279
  XL:       1280-1535
  2XL:      1536+

Type scale strategy:
  □ 8-step fluid (xs/sm/base/lg/xl/2xl/3xl/4xl with clamp)
  □ Breakpoint-step (per-element sizes at md / lg / xl)
  □ Custom — list per-element clamps

Spacing strategy:
  □ Fluid section/block/gap tokens
  □ Static rem with @media overrides

Container queries (component-level):
  □ Cards
  □ Sidebar widgets
  □ Modal contents
  □ N/A

Per-component reflow:
  □ Hero (1-col → 2-col @ 768)
  □ Nav (hamburger ↔ inline @ 768)
  □ Card grid (auto-fill minmax)
  □ Sidebar (stacked → side @ 1024)
  □ Form (stacked → inline @ 768)

Image strategy:
  □ aspect-ratio + object-fit
  □ <picture> art direction
  □ srcset + sizes
  □ loading="lazy" below fold

Verification:
  □ Test at 320 / 375 / 640 / 768 / 1024 / 1280 / 1440 / 1920
  □ Touch target check at mobile widths
  □ All derived values marked LOW confidence
  □ Designer review for derived breakpoints
```
