# LP Design Patterns

**Purpose:** LP structure and layout patterns by LP type and section.
**Read when:** Selecting LP structure, choosing section-level design patterns.

> **Headline formulas** (PAS / BAB / 4U / 4Ps) referenced below are defined in `copy-lp-authoring.md` (sections "Headline Formulas" and "Formula Selection by Audience State"). This file specifies which formula fits each LP type and the section flow around it — not the formula mechanics.

---

## LP Type Patterns

### 1. SaaS Product LP

**Framework:** AIDA (first-time visitors) or PAS (problem-aware audience) — see `copy-lp-authoring.md#headline-formulas`
**Hero layout:** Pattern A (left text + right screenshot)
**CTA:** "Start free" / "14-day free trial"

**Section flow:**
1. Hero — product screenshot + value proposition
2. Pain Points — 3 key challenges
3. Solution — product intro + demo video
4. Benefits — 3–5 with icons
5. Social Proof — logo wall + testimonials
6. How It Works — 3-step process
7. Features — grid or tabs
8. Pricing — 3-tier comparison
9. FAQ — 5–7 objection handlers
10. Final CTA — free trial push

### 2. Lead Generation LP

**Framework:** PAS — see `copy-lp-authoring.md#pas--problem--agitate--solution`
**Hero layout:** Pattern D (split with form)
**CTA:** "Download free guide"
**Form:** 2–3 fields maximum

**Section flow:**
1. Hero — problem headline + inline form
2. Pain Amplification — data/statistics to concretize the problem
3. Solution Teaser — overview of what they'll get
4. What You Get — content preview (TOC, sample pages)
5. Author/Expert Proof — credentials, qualifications
6. Testimonials — from existing downloaders
7. Final CTA + Form — repeat form

### 3. Event / Webinar LP

**Framework:** 4Ps (Promise → Picture → Proof → Push) — 4Ps is event-LP-specific; for general formula selection see `copy-lp-authoring.md#formula-selection-by-audience-state`
**Urgency elements:** countdown timer + remaining seats
**CTA:** "Register free" / "Reserve your seat"

**Section flow:**
1. Hero — event name + date/time + registration CTA
2. What You'll Learn — 3–5 takeaways
3. Speaker Profiles — bios and credentials
4. Agenda — timeline
5. Past Event Proof — attendee testimonials + metrics
6. FAQ — logistics (how to join, recording availability)
7. Countdown + Final CTA

### 4. E-commerce Product LP

**Framework:** BAB — see `copy-lp-authoring.md#bab--before--after--bridge`
**Trust:** money-back guarantee badge required
**CTA:** "Buy now" / "Add to cart"

**Section flow:**
1. Hero — product image + price + purchase CTA
2. Problem/Before — life without the product
3. Product Benefits — life with the product
4. Product Demo — usage video/GIF
5. Social Proof — reviews + star ratings
6. Comparison — vs competitors table
7. Guarantee — refund/quality guarantee
8. Bundle/Upsell — set offers
9. Final CTA + Urgency

---

## Calm UI Landing Page Design

### Principles

| Principle | Do | Don't |
|-----------|-----|-------|
| Cognitive Clarity | Clear value proposition, generous whitespace, typographic hierarchy | Competing CTAs, information overload, visual noise |
| Trust Through Calm | Real testimonials, transparent pricing, honest copy | Fake urgency timers, "only 3 left" fabrications, hidden fees |
| Functional Minimalism | 1 primary CTA per viewport, restrained color palette | Rainbow gradients, auto-playing video, notification pop-ups |
| Progressive Information | Reveal detail on demand, scannable sections | Wall-of-text hero, collapsible FAQ hiding critical info |

## Visual Effect Rules

- Gradient-mesh or animated backgrounds: hero only, 15-30s per cycle, with an overlay that keeps text contrast.
- Scroll effects: CSS `animation-timeline: scroll()` / `view()` behind `@supports`, with a static fallback; delegate to Flow or Artisan. Keep each scrollytelling scene to one viewport height, and use it only for complex products (data-heavy, multi-step).
- View Transitions: multi-step form steps and hero-to-content navigation, with a non-animated fallback.
- Bento grid: an alternative to card grids for features; the largest cell holds the primary feature, one column on mobile.
- Text-only hero: oversized headline with `text-wrap: balance`.
- Framework: match the existing stack. For a new static or content LP default to Astro; use Next.js or SvelteKit when personalization or an existing app requires it.

---

## Hero Section Visual Patterns

### Hero Layout Structures (ASCII)

```
Pattern A: Left Text + Right Image      Pattern B: Center Text + BG Image
┌──────────┬──────────┐                 ┌─────────────────────┐
│ Headline │          │                 │    ░░░░░░░░░░░░░    │
│ Sub      │  Hero    │                 │    Headline         │
│ CTA [█]  │  Image   │                 │    Sub              │
│          │          │                 │    CTA [█]          │
└──────────┴──────────┘                 └─────────────────────┘

Pattern D: Split with Form
┌──────────┬──────────┐
│ Headline │ [Form]   │
│ Sub      │ Name     │
│ Bullets  │ Email    │
│          │ [Submit] │
└──────────┴──────────┘
```

Note: Video background hero (formerly Pattern C) is not recommended — conflicts with LCP ≤ 2.5s target.

## Section-Level Patterns

### Pain Section

| Pattern | Structure | Best for |
|---------|-----------|----------|
| **Statistics-Driven** | Large number + supporting text (e.g., "73% of companies still use spreadsheets") | B2B, data-oriented audience |
| **Checklist** | ☑ list of pain points + transition CTA ("If any apply, we have a solution →") | Broad audience, quick scanning |

### Benefits Section

| Pattern | Structure | Best for |
|---------|-----------|----------|
| **Icon Grid** | 3–5 cards: icon + title + 1-line description | Most LPs |
| **Before/After** | Two-column comparison (❌ before vs ✅ after) | Transformation-focused products |

### How It Works

- Always 3 steps (cognitive simplicity).
- Structure: step number → title → 1-line description.
- Connect steps visually with arrows or a progress line.

### Pricing Section

- Highlight recommended plan visually (border, badge, background).
- Show annual billing toggle with discount percentage.
- CTA button on every plan.
- 3-tier is standard: Free / Pro (recommended) / Enterprise.

### FAQ Section

- Design as objection handlers, not generic Q&A.
- Map objections to FAQ format:
  - "Too expensive" → "Tell me about pricing plans" → respond with ROI.
  - "Seems hard" → "How long to set up?" → emphasize simplicity.
  - "Can I trust you?" → "Is it secure?" → certifications and track record.
  - "Not urgent" → "When should I start?" → frame opportunity cost.

---

## A/B Testing Platform Landscape

Referenced from `SKILL.md` -> Subcommand Dispatch.

When delegating variant execution to Experiment, specify the target platform from current options:

| Platform | Architecture | Best For | Pricing model |
|----------|-------------|----------|---------------|
| **GrowthBook** | Warehouse-native; open source | Data/engineering teams with existing data warehouse; statistical rigor (CUPED, post-stratification) | Free OSS self-hosted; per-user cloud plan |
| **PostHog** | All-in-one (analytics + experiments + session replay) | Product teams wanting no-SQL setup; generous free tier | Usage-based with a free tier |
| **Statsig** | Large-scale feature flags; brand and customers taken over by Amplitude in May 2026, original team at OpenAI | High-volume experimentation; confirm roadmap and data terms with Amplitude before adopting | Contact sales |
| **Optimizely** | Enterprise; visual editor | Marketing/non-dev teams; WYSIWYG variant creation | Enterprise contract |

Read current prices and free-tier limits from the vendor page. Sources: [GrowthBook — Best A/B Platforms 2025](https://blog.growthbook.io/the-best-a-b-testing-platforms-of-2025/), [Amplitude — Amplitude and Statsig Partnership](https://www.amplitude.com/blog/amplitude-and-statsig-partnership).

### Consent Mode v2 & Analytics

Google Consent Mode v2 is mandatory since March 2024 for EEA/UK traffic. From July 21, 2025, Google began disabling advertising features (remarketing, conversion tracking, demographic reporting) for accounts without compliant implementation. LP analytics specs must include:

- **CMP integration** with `ad_user_data` and `ad_personalization` signals (two parameters added in v2).
- **Advanced mode** (behavioral modeling): recovers up to 70% of lost attribution data from non-consenting users — specify this in analytics requirements handed off to Growth.
- **`ad_storage` is the only gate for Google Ads data** since June 15, 2026; the GA4 Google Signals toggle no longer stops it.
- **GA4 + GTM Server-Side**: for high-traffic LPs, server-side tagging reduces client-side script load and improves INP.

Source: [Secure Privacy — Consent Mode GA4 2025](https://secureprivacy.ai/blog/google-consent-mode-ga4-cmp-requirements-2025), [Google Tag Platform — Consent setup](https://developers.google.com/tag-platform/security/guides/consent).

---

## Standard Section Map

Referenced from `SKILL.md` -> LP Structure Frameworks.

### Standard Section Map

```
┌─────────────────────────────────────────────┐
│ 1. HERO (First View)                        │
│    Headline + Sub + CTA + Hero Image/Video  │
├─────────────────────────────────────────────┤
│ 2. PAIN / PROBLEM                           │
│    Target's current frustration              │
├─────────────────────────────────────────────┤
│ 3. SOLUTION OVERVIEW                        │
│    What you offer (high level)               │
├─────────────────────────────────────────────┤
│ 4. BENEFITS (not features)                  │
│    3-5 benefit blocks with icons             │
├─────────────────────────────────────────────┤
│ 5. SOCIAL PROOF                             │
│    Testimonials / logos / numbers             │
├─────────────────────────────────────────────┤
│ 6. HOW IT WORKS                             │
│    3-step process visualization              │
├─────────────────────────────────────────────┤
│ 7. FEATURES (detail)                        │
│    Feature grid or comparison table          │
├─────────────────────────────────────────────┤
│ 8. PRICING / OFFER                          │
│    Pricing table or special offer            │
├─────────────────────────────────────────────┤
│ 9. FAQ                                      │
│    Objection-handling disguised as FAQ        │
├─────────────────────────────────────────────┤
│ 10. FINAL CTA                               │
│     Urgency + last push + form/button        │
└─────────────────────────────────────────────┘
```
