# Topic DNA

## Purpose

Topic DNA — the intersection of Tech × Domain × Perspective — gives every profile, post, talk, and interview one unifying axis.

## Scope Boundary

- IN scope: positioning statement authoring, Tech × Domain × Perspective triangulation, content-pillar derivation, defensibility audit, durability check, audience-fit verification.
- OUT of scope: publishing strategy and content calendar (`brand content`), platform profile copy (`brand profile` / `brand bio`), portfolio architecture (`brand portfolio`), full-funnel marketing (delegate to `growth` / `funnel`).

## Core Concepts

### The Triangulation

A defensible niche sits at the intersection of three axes:

| Axis | Question | Examples |
|------|----------|----------|
| Tech | What do you build with? | Rust, TypeScript, Postgres, Kubernetes, ML, Game engine |
| Domain | What domain do you build for? | Fintech, biotech, devtools, climate, music, accessibility |
| Perspective | What is your distinctive angle? | Performance obsessive, accessibility-first, indie-hacker, security-first, teaching-driven, OSS maintainer |

A pure-Tech identity ("Rust engineer") is replaceable. A pure-Domain identity ("fintech engineer") is generic. A pure-Perspective identity ("performance obsessive") is too vague. The Tech × Domain × Perspective intersection is where credibility compounds.

### Defensibility Audit

A Topic DNA must be:

| Test | Question |
|------|----------|
| Specific | Can someone repeat it back accurately after one read? |
| Defensible | Are there fewer than 100 engineers globally who hold this exact intersection? |
| Demonstrable | Can you point to 3+ public artifacts (repos / posts / talks) that prove it? |
| Audible | When others describe you, do they use words from your Topic DNA? |
| Durable | Will this still be relevant in 12 months? In 3 years? |
| Genuine | Do you actually want to do this work, or are you chasing a trend? |

If all six pass, the Topic DNA is shipping-ready.

### Durability vs Trend

Avoid Topic DNA tied to single technologies that age fast:

| Risk | Trend | Durable Reframe |
|------|-------|-----------------|
| High | "Web3 NFT engineer" (2021) | "Distributed systems with cryptographic verification" |
| High | "Prompt engineering specialist" (2024) | "AI evaluation and reliability for production systems" |
| Medium | "Tailwind CSS expert" | "CSS architecture for maintainable design systems" |
| Low | "TypeScript performance optimization" | (the work and language are stable) |

Tech component should be a class of problem, not a hype tool.

### Content Pillars from Topic DNA

Once Topic DNA is set, content automatically derives:

| Topic DNA | Pillar 1 | Pillar 2 | Pillar 3 | Pillar 4 |
|-----------|----------|----------|----------|----------|
| "Postgres performance for fintech" | Index design | Query plans | Replication / HA | Compliance & audit |
| "TypeScript DX in monorepos" | Type system depth | Tooling (ts-config, build) | Editor / LSP integration | Migration patterns |
| "Accessibility-first React" | ARIA patterns | Keyboard / focus | Screen-reader testing | Color & contrast tooling |

Aim for **3–5 pillars**. Each pillar generates years of articles, talks, and projects.

### The 80/20 Rule

- **80%** of content within Topic DNA pillars (depth signal).
- **20%** outside the pillars (breadth signal — keeps you human).

Below 80% on-pillar dilutes positioning. Above 95% becomes one-note.

### Audience Fit

Topic DNA must intersect a real audience:

| Audience size | Signal |
|---------------|--------|
| < 1,000 globally | Niche of niche; possibly too narrow unless fee per client is high |
| 1,000–10,000 | Healthy expert niche |
| 10,000–100,000 | Strong niche; can sustain courses, books, conferences |
| 100,000+ | Mass-market expertise; harder to differentiate |

Smaller niches monetize per-client at higher rates; larger niches at scale via products. Pick based on monetization preference.

### Two-Tier Strategy

Some engineers maintain:

- **Primary Topic DNA** — used in headline, About, conference bios.
- **Secondary Topic DNA** — used for side-projects, experiments, hobby.

Two-tier is fine if both are clearly demarcated. The risk is signal dilution if both appear at primary positions.

### Evolution Cadence

Topic DNA should evolve every **18–36 months**, not quarterly. Stability builds credibility; constant rebranding signals confusion.

| Trigger to update | Healthy |
|-------------------|---------|
| Major career change (role, industry) | yes |
| Public artifact corpus shifted significantly | yes |
| Audience grew beyond original niche | yes |
| You stopped enjoying the work | yes |
| Trend is fading | yes (re-anchor on durable skill) |
| New tool dropped this week | no |
| Quarterly "rebrand" cycle | no |

## Workflow

1. **List 5 tech axes / 3 domains / 5 perspectives** from real shipped work.
2. **Form 5 candidate triangulations**.
3. **Draft a one-sentence positioning** per candidate.
4. **Run defensibility audit** — 6 checks (specific / defensible / demonstrable / audible / durable / genuine).
5. **Audience-fit check** — niche size estimate.
6. **Derive 3–5 content pillars** from the chosen Topic DNA.
7. **Apply 80/20 ratio plan** for content allocation.
8. **Document Topic DNA** in a single canonical artifact (used to seed bio, profile, talks).
9. **Set evolution review** for 18–36 months out.
10. **Continue** with `brand bio` for platform variants, `brand portfolio` for site IA, or `brand content` for content amplification.

## Output Template

```yaml
topic_dna:
  primary:
    one_sentence: "Postgres performance specialist for fintech systems with a compliance-first lens."
    tech: postgres
    domain: fintech
    perspective: compliance_first
    defensibility:
      specific: PASS
      defensible: PASS    # ~50 globally
      demonstrable: PASS  # 3 OSS contributions, 4 articles, 2 talks
      audible: PASS       # peers describe me with these terms
      durable: PASS       # 3-year horizon
      genuine: PASS       # genuinely interested
    audience_estimate:
      size_band: 5000_to_15000
    content_pillars:
      - id: P1
        name: "index design and bloat management"
        share_pct: 25
      - id: P2
        name: "query plan diagnostics under load"
        share_pct: 25
      - id: P3
        name: "replication, HA, and audit logging"
        share_pct: 20
      - id: P4
        name: "compliance, regulatory query patterns (PCI/SOX/MAS)"
        share_pct: 20
      - id: P5
        name: "off-pillar (cooking, climbing, side bets)"
        share_pct: 10
    on_pillar_target_pct: 80
    review_due: 2027-10-01
  secondary:
    enabled: no
  handoff:
    bio: derive_platform_variants
    portfolio: site_ia
    blog: pillar_calendar
    sns: zero_click_publishing
```

## Rejection Rules

- More than one Tech or a hype tool in the headline.
- Vague Perspective ("quality-focused", "team player").
- Aspirational DNA before public artifacts back it up.
- Niche under 1,000 people globally without a high fee-per-client model, or over 100,000 with no differentiation.
- Positioning that needs more than one sentence to explain.
- Overlapping pillars, fewer than 3, or more than 5.
- On-pillar share below 70% or at 100%.

## Deliverable Contract

A Topic DNA package is complete when:

- One-sentence positioning written.
- Tech / Domain / Perspective named explicitly.
- Defensibility audit passes 6/6 checks.
- Audience size band estimated.
- 3–5 content pillars derived with share % summing to 100.
- 80/20 on-pillar policy stated.
- Review date set 18–36 months out.
- Handoff briefs prepared for `brand bio`, `brand portfolio`, and `brand content`.
