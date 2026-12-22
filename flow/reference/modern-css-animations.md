# Modern CSS Animations

Purpose: Use this file when modern platform APIs can replace JavaScript or simplify animation architecture.

Native platform motion defaults (Material 3 Expressive, Liquid Glass) are covered in `reference/spring-physics.md`.

## Feature Gate Table

Support as of 2026-12-22 from the `web-features` dataset ([webstatus.dev](https://webstatus.dev/)). Re-check before relying on a row that is not Baseline.

| Feature | Use For | Support |
|---------|---------|---------|
| View Transitions (same-document) | SPA transitions, shared elements | Baseline Newly 2025-10 (Chrome 111, Safari 18, Firefox 144) |
| View Transitions (cross-document) | MPA transitions via `@view-transition { navigation: auto }` on both pages | Baseline Newly 2026-12 (Chrome 126, Safari 18.2, Firefox 162) |
| `@starting-style` + `transition-behavior: allow-discrete` | Dialog / popover entry and exit | Baseline Newly 2024-08 |
| Scroll-driven animations | Progress bars, scrubbed reveals | Baseline Newly 2026-10 (Chrome 115, Safari 26, Firefox 159); keep `@supports` |
| Scroll-triggered animations | Time-based reveals fired by scroll | Chrome 146+ only; `@supports` required |
| Container scroll-state queries | Sticky shadow, snap indicators | Chromium only; `@supports` required |
| `interpolate-size`, `calc-size()` | `height: auto` animation | Chrome 129+ only; progressive enhancement |
| `linear()` easing | Bounce, elastic, spring | Baseline Widely |
| `@property` | Gradients and other custom-property animation | Baseline Newly 2024-07 (Firefox 128+) |

## Progressive Enhancement Rules

- Use `@supports` to gate every feature that is not Baseline.
- Provide a CSS-only baseline before adding advanced behavior; content must be visible without the animation.
- Prefer View Transitions for context-preserving route changes, not every navigation.
- Do not use scroll-driven motion for key affordances or essential content visibility.
- Do not use `@property` when a standard property animation is enough.

## Implementation Traps

- Dialog / popover exit: transition `display` and `overlay` with `allow-discrete`, and declare `@starting-style` on the **open** state (`dialog[open]`, `:popover-open`). On the closed state it has no effect.
- Scroll-driven reveal: `animation-timeline: view()` with `animation-range: entry 0% entry 60%`, nested in `prefers-reduced-motion: no-preference`.
- Intrinsic size: set `interpolate-size: allow-keywords` on an ancestor. Fallback is the `grid-template-rows: 0fr / 1fr` pattern. One end of the animation must be a `<length-percentage>`.
- Scroll-state queries: the queried element is a descendant of the `container-type: scroll-state` element, never the container itself. Fallback is `IntersectionObserver` or static styling.
- Prefer `linear()` over JS easing for single transitions; keep GSAP or Motion for orchestrated sequences.

## Scroll-Triggered vs Scroll-Driven

| Aspect | Scroll-Driven | Scroll-Triggered |
|--------|---------------|------------------|
| Timeline | Scroll position controls progress | Time-based (plays at own pace) |
| Use case | Progress bars, parallax | Entrance reveals, count-ups |
| API | `animation-timeline: scroll()/view()` | `timeline-trigger` + `animation-trigger` |

```css
@supports (timeline-trigger: --reveal view()) {
  .card {
    timeline-trigger: --reveal view() entry 50%;
    trigger-scope: --reveal;
    animation: fadeUp 400ms ease-out both;
    animation-trigger: --reveal play-once;
  }
}
```

`@scroll-trigger` does not exist. The trigger is a property on the observed element, and fallback is `IntersectionObserver` + class toggle. [Source: [MDN timeline-trigger](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/timeline-trigger)]
