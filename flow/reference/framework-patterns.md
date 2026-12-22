# Framework Patterns

Purpose: Use this file when Flow work must match a specific frontend framework or motion library.

## Contents
- Framework defaults
- Reduced-motion hooks
- When to choose CSS vs JS

## Framework Defaults

| Framework | Preferred Approach | Use JS When | Reduced Motion Hook |
|-----------|--------------------|-------------|---------------------|
| Tailwind | `transition-*`, `animate-*`, custom keyframes | Gesture physics, orchestration, shared layout | `motion-safe:` / `motion-reduce:` |
| React | CSS first, then Motion (`motion/react`) | Gesture, layout transitions, drag, sequencing | `useReducedMotion()` from `motion/react` |
| Vue | `<Transition>` / `<TransitionGroup>` | JS hooks or WAAPI when CSS is insufficient | media query or app-level flag |
| Svelte | `transition:` / `in:` / `out:` / `animate:flip` | Custom gesture or timeline logic | media query or store-driven flag |
| Vanilla JS | CSS transitions or `element.animate()` | WAAPI control, imperative sequencing | `matchMedia('(prefers-reduced-motion: reduce)')` |
| Next.js | CSS or Motion; `@view-transition` for MPA | Shared layout, page choreography | same as React |
| Astro | CSS first, `@view-transition { navigation: auto }` | Cross-page progressive enhancement | media query |

## Library Selection

| Situation | Choice |
|---|---|
| Hover, state, simple entry | CSS, no library |
| Vanilla JS, simple animation | `animate` from `motion` (WAAPI-based) |
| React / Vue, springs, layout, gestures | Motion (`motion/react`, `motion-v`); `framer-motion` is the old package name |
| Complex timeline, pin or scrub sequences | GSAP 3.13+ (all plugins free, commercial use included) [Source: [GSAP 3.13](https://gsap.com/blog/3-13/)] |

## Implementation Rules

- Tailwind: keep motion inside utility scale or tokenized custom keyframes.
- React: avoid JS animation libs for simple hover and state changes.
- Vue: prefer CSS transitions before JS hooks.
- Svelte: use built-in transitions before custom functions.
- Vanilla: prefer WAAPI over ad hoc `setTimeout` choreography.
- Next.js and Astro: use View Transitions as progressive enhancement, not a hard dependency.
