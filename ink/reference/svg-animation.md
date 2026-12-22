# SVG Animation Reference

Purpose: Author animated SVG assets (loaders, status transitions, microinteractions) using SMIL, CSS, or a hybrid of both. Pick the technique that matches the browser target, file-size budget, and interactivity needs — and ship a reduced-motion fallback by default.

## Scope Boundary

- **ink `animate`**: SMIL `<animate>` / `<animateTransform>` / `<animateMotion>` inside the SVG, CSS `@keyframes` driving SVG shapes, path morphing, reduced-motion variants shipped alongside the asset.
- **Flow (elsewhere)**: DOM-level CSS/JS animation of HTML elements, scroll-driven animations, View Transitions API, orchestration across an entire page.
- **Artisan (elsewhere)**: React/Vue component wiring that toggles SVG animation classes or mounts/unmounts animated icons.
- **Palette (elsewhere)**: interaction quality review and motion-accessibility audits.

If the hypothesis is "does this icon itself animate?" → `animate`. If it is "does this page transition feel right?" → Flow.

## Beyond Hand-Authored SVG: When to Hand Off

Rule: keep micro-motion (≤ 600 B added, single icon) in SVG; escalate to dotLottie when a designer brings complex After Effects timing curves, to Rive for interactive state machines, and to Motion or GSAP for app-level orchestration. Check the current license and runtime size at the tool's own site before adopting one.

## SMIL vs CSS Decision Matrix

| Concern | SMIL | CSS | Hybrid |
|---------|------|-----|--------|
| Browser support | All modern evergreen browsers | Universal | Pick CSS for transforms, SMIL for path data |
| Path morphing (`d` attr) | Native (`<animate attributeName="d">`) | `d: path()` works only where the browser supports it as a CSS property | SMIL for `d`, CSS for color |
| Interactivity (`:hover`, class toggle) | Possible via `begin="mouseover"` but awkward | Natural via `:hover` / class | CSS for state, SMIL for shape |
| External standalone `.svg` (no host CSS) | Self-contained — works in `<img src>` | Requires inline `<svg>` or `<style>` inside | SMIL wins for portable loaders |
| File-size cost | +50-200 B per animation element | +100-400 B per keyframe block | Additive |
| Reduced-motion | Must be gated manually | `@media (prefers-reduced-motion)` works | CSS gate controls both |

Default: **CSS** for inline SVG inside an app. **SMIL** for portable standalone `.svg` (loader shipped as a single file, email-friendly, used in `<img>`).

## Workflow

1. **Declare intent**: loader / status transition / hover feedback / path morph. Decide loop count and total duration up front.
2. **Pick technique** from the matrix above.
3. **Constrain to transform + opacity** wherever possible (GPU-composited, no layout/paint).
4. **Author** — write the animation on the smallest element necessary.
5. **Gate on `prefers-reduced-motion`** before shipping.
6. **Measure** — confirm total file size delta is within the 4 KB per-icon budget.

## SMIL Pattern

```xml
<!-- Rotating spinner (portable, works in <img src>) -->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" role="img" aria-label="Loading">
  <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"
          stroke-dasharray="40 20" stroke-linecap="round">
    <animateTransform attributeName="transform" type="rotate"
                      from="0 12 12" to="360 12 12"
                      dur="1s" repeatCount="indefinite"/>
  </circle>
</svg>
```

A path morph interpolates only when both `d` values have the same commands in the same order.

## Reduced-Motion Handling

Every animated icon ships a reduced-motion variant. Two acceptable strategies: disable the animation, or substitute a non-motion cue such as an opacity fade.

For SMIL (no media query), inline a `<script>` guard or author two asset variants and let the consumer pick. Flow owns page-level orchestration; `animate` owns the asset-level guard.

## Performance Checklist

- Animate `transform` / `opacity` only. Avoid `stroke-dashoffset` fast loops (paint cost adds up on many concurrent icons).
- Use `will-change: transform` sparingly — only on icons known to animate continuously.
- Keep `repeatCount="indefinite"` loops to one or two per viewport.
- For spinners in a list (table rows, toast stacks), share a single `<symbol>` via sprite and reference with `<use>` — one animation, N references.
- Total added bytes per animated icon should stay under 600 B (gzipped) — more means the animation is over-specified.

## Anti-Patterns

- No `prefers-reduced-motion` fallback — WCAG 2.3.3 / vestibular accessibility failure.
- Animating `cx` / `cy` / `r` / `width` at 60 fps — paint-bound and janky on mobile.
- Using SMIL inside inline SVG that already has CSS available — mixes paradigms without reason.
- Stacking 20+ animated spinners on one screen — GPU memory and compositor pressure.
- Importing the entire `motion` (formerly framer-motion) library for a single icon spin — use `motion/react` named imports and tree-shake, or stay in CSS.

## Handoff

**To Artisan:** animation class names, state-trigger contract (`data-state="loading"` → CSS applies), reduced-motion behavior expected, whether the icon is in a sprite or inline.
**To Flow:** if the animation is part of a larger page transition, hand off total duration, easing, and the shape boundaries so Flow can orchestrate surrounding DOM.
**To Vitrine:** story variants for `default`, `animating`, and `prefers-reduced-motion: reduce` so the catalog captures all three states.
