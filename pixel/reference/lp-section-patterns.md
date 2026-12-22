# LP Section Patterns

**Purpose:** Identification heuristics, CTA rules, and composition rules for common LP (Landing Page) sections.
**Read when:** You need to identify or generate code for LP sections from a mockup image.

## Contents
- Section Identification Heuristics
- Hero Section Variations
- CTA Placement Strategy
- LP Performance Checklist
- LP Accessibility Requirements
- Section Composition Rules

---

## Section Identification Heuristics

When scanning a mockup, identify sections by these visual cues:

| Section | Primary Cues | Secondary Cues |
|---------|-------------|----------------|
| Hero | Full-width, largest text on page, prominent button | Background image/gradient, above fold |
| Navigation | Top-positioned bar, logo on left | Horizontal links, hamburger icon, sticky behavior |
| Features | Repeated item pattern (3-4 items) | Icons/images + text pairs, grid layout |
| Pricing | Cards with price numbers | Plan names, feature lists, highlighted "recommended" |
| Testimonials | Quoted text, avatar photos | Company logos, star ratings, carousel indicators |
| FAQ | Question-answer pairs | Accordion indicators (+/−/▼), alternating styling |
| CTA | Centered heading + button | Contrasting background color, urgency language |
| Footer | Bottom of page, multi-column | Small text, social icons, copyright line |

### Confidence Rules for Section Detection

- **HIGH**: 3+ primary cues match → proceed with identified pattern
- **MEDIUM**: 1-2 primary cues match → apply pattern but annotate uncertainty
- **LOW**: Only secondary cues → generate generic section, flag for review

---

## Hero Section Variations

| Variant | Detection Cue | Modification |
|---------|---------------|-------------|
| Split hero | Image on one side, text on other | Use `display: grid; grid-template-columns: 1fr 1fr` |
| Video background | Play button or motion indicators | Replace `<img>` with `<video autoplay muted loop>` |
| Gradient overlay | Translucent color over image | Add `::after` pseudo-element with gradient |
| Text-only | No background image | Remove background layer, adjust typography |

---

## CTA Placement Strategy

CTAs should appear in at least **5 locations** throughout the LP:

1. **Hero section** — primary CTA
2. **After social proof** — reinforcement
3. **After features/benefits** — when value is understood
4. **After pricing** — decision point
5. **Final CTA section** — last chance, before footer

- Put anxiety-reducing microcopy under each CTA button ("No credit card required · Cancel anytime").
- A sticky mobile CTA must not cover >30% of the viewport (Google Better Ads Standards); set `scroll-padding-bottom` so it never obscures a focused element (WCAG 2.4.11).

## LP Performance Checklist

### Hero Image (LCP Target ≤ 2.5s)

- `fetchpriority="high"` on the hero image; never `loading="lazy"` above the fold
- AVIF with WebP/JPEG fallback in `<picture>`
- Explicit `width` and `height` to prevent CLS
- Inline critical CSS for the hero section
- `loading="lazy"` plus explicit dimensions below the fold

## LP Accessibility Requirements (WCAG 2.2)

### Key Requirements for LP

| Criterion | Level | LP Impact |
|-----------|-------|-----------|
| 2.4.11 Focus Not Obscured | AA | Sticky header/CTA must not cover focused elements |
| 2.5.8 Target Size (Min) | AA | All buttons/links ≥ 24x24px (44x44px recommended) |
| 3.3.7 Redundant Entry | A | Multi-step forms must pre-fill previously entered data |
| 1.4.3 Contrast | AA | Text over a hero image needs an overlay that reaches 4.5:1 |
| 3.3.8 Accessible Auth | AA | Avoid CAPTCHA; use reCAPTCHA v3 (invisible) |

## Section Composition Rules

1. **Order matters**: Sections should follow the mockup's vertical order exactly.
2. **Background alternation**: Alternate between base and raised backgrounds as seen in mockup.
3. **Spacing consistency**: Use the same section padding throughout unless the mockup clearly differs.
4. **ID anchors**: Add `id` attributes to sections for navigation link targets.
5. **One purpose per section**: Each `<section>` should serve a single clearly identifiable purpose.
6. **CTA repetition**: Place CTAs in at least 5 locations throughout the page.
7. **Performance layering**: Use `content-visibility: auto` with `contain-intrinsic-size` on below-fold sections.
8. **Aligned card rows**: Pricing and feature cards whose rows line up in the mockup use `subgrid`, not `min-height`.
9. **Semantic landmarks**: Use `<header>`, `<nav>`, `<main>`, `<section>`, `<footer>` for accessibility.
