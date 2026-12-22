# Animation Extraction

Reference for Pixel's `animation` recipe. Extract micro-interactions from mockup signals (motion blur, ghost frames, multi-keyframe). Define interaction states, transition tokens, easing curves, reduced-motion fallback, and performance budget.

> Static mockups rarely encode motion. Most animation values are inferred from designer intent (signals like motion blur, ghost frames, hover-state mockups). Mark all derived motion values as LOW confidence.

---

## 1. Mockup Motion Signals

| Signal in mockup | Implies |
|---|---|
| Motion blur / streak lines | Translation animation, fast easing |
| Ghost frames (multiple semi-transparent copies) | Multi-keyframe animation, slow ease |
| Drop shadow with offset | Hover lift state |
| Two states side-by-side (default + hover) | Hover transition needed |
| Arc / curve overlay | Custom path animation |
| "Loading" placeholder bars / shimmer | Skeleton screen animation |
| Numbered annotations / state callouts | Multi-step interaction |
| Pulsing dot / ring | Attention-grabbing animation |
| Folded corner / page-turn imagery | Reveal / accordion animation |

---

## 2. Interaction State Matrix

For each interactive element, define all 5 states:

| State | Purpose | Visual change |
|---|---|---|
| `default` | Resting | Base styles |
| `hover` | Cursor over (pointer-fine only) | Subtle elevation, color shift |
| `focus` (`focus-visible`) | Keyboard focus | Visible outline (≥ 2px, ≥ 3:1 contrast) |
| `active` | Press (mousedown / touchstart) | Slight scale-down or color darken |
| `disabled` | Non-interactive | Reduced opacity, no pointer |

## 3. Motion Tokens

```css
:root {
  /* Durations */
  --motion-instant: 0ms;
  --motion-fast: 150ms;        /* hover, focus, small UI feedback */
  --motion-base: 250ms;        /* most transitions */
  --motion-slow: 400ms;        /* modals, drawers, layout changes */
  --motion-slower: 600ms;      /* page-level transitions */

  /* Easing — favor cubic-bezier over linear/ease */
  --ease-linear: linear;
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);     /* gentle exit */
  --ease-in: cubic-bezier(0.7, 0, 0.84, 0);      /* sharp entry */
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1); /* smooth both */
  --ease-bounce: cubic-bezier(0.68, -0.55, 0.265, 1.55); /* playful overshoot */
}
```

## 4. Reduced-Motion Fallback (CRITICAL)

**`prefers-reduced-motion: reduce` must be honored** on every derived animation; a missing fallback is an a11y violation.

- Keep ESSENTIAL animations (loading spinners, progress) — they communicate state. Reduce DECORATIVE animations.
- Prefer a targeted override (drop transform motion, keep an opacity-only fade) over the global `0.01ms` reset.

---

## 5. Performance Budget

- Animate `transform` and `opacity` only; `filter` sparingly.
- Layout-trigger properties (`width`, `height`, `top`, `left`, `margin`, `padding`) are forbidden. Use `scale()` / `translate()`, `clip-path`, or the `grid-template-rows: 0fr -> 1fr` pattern.
- `transition: all` is forbidden; name each property.
- `will-change` only while the animation is active.
- Keep transitions under 400ms; `ease-out` is the default, bounce only for delight moments and never on navigation.
- Wrap hover effects in `@media (hover: hover) and (pointer: fine)` and pair every `:hover` with `:focus-visible`.

---

## 6. Decision Walkthrough Template

```
Element: ____________________
Mockup signals: motion blur / ghost frames / hover-state shown / state callouts / N/A

State matrix:
  □ default  styles: ____
  □ hover    transition: ____  delta: ____
  □ focus    outline: ____
  □ active   transform: ____
  □ disabled opacity: ____

Motion tokens used:
  Duration: instant / fast / base / slow / slower
  Easing: out / in / in-out / bounce / linear

Composite-safe properties only?
  □ transform (translate/scale/rotate)
  □ opacity
  □ filter (verify GPU support)
  Layout-trigger properties avoided?
  □ Yes / No (justify)

Reduced-motion fallback:
  □ Animation disabled OR
  □ Reduced to opacity-only fade OR
  □ Essential animation kept (state communication)

Performance budget:
  Estimated frame cost: ____ ms (target ≤ 16ms for 60fps)
  will-change applied: only during animation / never / always (FIX)

Accessibility:
  □ focus-visible state present
  □ hover wrapped in @media (hover: hover)
  □ Sufficient contrast in all states

Confidence: LOW (derived from static mockup) — designer review needed
```
