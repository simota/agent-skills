# CRO (Conversion Rate Optimization) Patterns

## Benchmarks (planning baseline, 2026 studies)

| Metric | 2026 figure | Source |
|--------|------------|--------|
| Average landing-page conversion (all industries) | **4.6%** (top 10% ≥ 11.5%) | searchlab.nl 2026 CRO stats |
| E-commerce conversion | 1–4% typical, 5%+ high-performer | crobenchmark.com |
| Cart abandonment (all e-comm) | **70–72%** (mobile 73–75%, desktop 65–68%) | Baymard 2026 |
| Top abandonment reasons | High shipping cost **49%**, account required **24%** | Baymard |
| Form fields → conversion | 3 fields **23.1%**, 5 fields **17.0%**, 7 fields **11.4%**, 10+ fields **6.9%** | digitalapplied.com 2026 |
| Multi-step vs single-page form | **+14%** for multi-step | digitalapplied.com 2026 |

[Source: Baymard Institute — *Cart Abandonment Rate 2026*, https://baymard.com/lists/cart-abandonment-rate]
[Source: Searchlab — *CRO Statistics 2026*, https://searchlab.nl/en/statistics/conversion-optimization-statistics-2026]
[Source: Digital Applied — *Form Conversion Rate Benchmarks 2026*, https://www.digitalapplied.com/blog/form-conversion-rate-benchmarks-2026-data-points]

## Local Defaults

- CTA: action verb plus value ("Start free trial", not "Submit"), minimum 44x44px target, one primary action per view.
- Scarcity and urgency claims, customer counts, logos, and ratings must be true and verifiable. An invented "3 spots left" is a dark pattern and is prohibited.
- Exit intent: `mouseout` detection does not work on touch devices.
- Personalization: at minimum, separate first-time, returning, ad-referred, and AI-referred visitors. Render the neutral variant on the server so that personalization causes no layout shift.

## Test Method Selection

| Method | Use when |
|--------|----------|
| Fixed-split A/B | The decision needs an unbiased effect estimate (default; significance rules are in `SKILL.md`) |
| Multi-armed bandit | Short-lived campaigns where regret matters more than learning; do not report its lift as an A/B result |

Hand statistical design to `Experiment`.

## Micro-Conversion Scoring

Default intent weights: demo watched `10`, chat opened `7`, pricing page read to the end `5`, feature hovered `2`. Show a high-intent CTA at a session score of `>= 20`. Track these events only with the consent that applies to analytics (`code-standards.md`), and calibrate the weights against downstream conversion.
