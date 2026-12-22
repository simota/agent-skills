# Core Web Vitals Optimization

Purpose: Bolt thresholds, diagnosis order, and traps for LCP, INP, and CLS. Standard image, font, and script markup is model-known.

| Metric | Good | Needs Improvement | Poor |
|--------|------|-------------------|------|
| LCP | `<= 2.5 s` | `2.5 - 4.0 s` | `> 4.0 s` |
| INP | `<= 200 ms` | `200 - 500 ms` | `> 500 ms` |
| CLS | `<= 0.1` | `0.1 - 0.25` | `> 0.25` |

Judge at p75 of field data (CrUX or RUM), split by mobile and desktop. A page that passes Lighthouse but fails CrUX at p75 fails. INP is the vital most sites miss, so treat every change that touches the main thread as an INP risk.

## LCP

Identify the LCP element first; the fix depends on whether it is an image, text, or client-rendered content.

- Never lazy-load the LCP element. `loading="lazy"` on a hero image is the usual regression from a well-meant performance PR.
- Put `fetchpriority="high"` and a preload on one resource only; several high priorities cancel out.
- When the hero uses `srcset`, its preload needs matching `imagesrcset` and `imagesizes`, or the browser downloads two images.
- AVIF is smaller but decodes slower than WebP. On low-end mobile, measure both before choosing.
- For client-rendered content, move the element into SSR/SSG or streamed HTML before tuning assets.

## INP

Find the failing phase before fixing anything:

| Phase | Cause | Fix |
|-------|-------|-----|
| Input delay | long tasks already on the main thread | split tasks, move work to a worker, remove third-party scripts |
| Processing time | slow handlers | `startTransition` for non-urgent updates, virtualize, debounce |
| Presentation delay | large style/layout/paint work | batch DOM reads and writes, `contain`, `content-visibility` with `contain-intrinsic-size` |

- Use `scheduler.yield()` with feature detection and a `setTimeout(0)` fallback: [Safari does not support it](https://caniuse.com/mdn-api_scheduler_yield).
- Attribute INP in production with Long Animation Frames (`long-animation-frame` entries: `scripts[]`, `blockingDuration`) and `web-vitals/attribution`. `longtask` entries do not name the script.
- Memoization choices follow `reference/react-performance.md`.

## CLS

- Reserve space for media, ads, embeds, and late content; overlay toasts and banners instead of pushing content down.
- `font-display: swap` prevents invisible text but can still shift layout. Match the fallback font with `size-adjust` and the ascent/descent overrides.

## Speculative Loading

- Prefetch or prerender only likely next navigations, and only pages that are safe to load without a visit: no state-changing GET, no analytics counted before activation.
- Speculation Rules are progressive enhancement; the page must work without them.

## Monitoring

`web-vitals` v5 removed `onFID`; import `onLCP`, `onINP`, `onCLS`, `onTTFB`, and `onFCP`. Send with `navigator.sendBeacon`, and record `id`, `delta`, `rating`, and `navigationType` with each value.
