# Pictogram Design

## Purpose

Pictograms are not icons. Icons live in UI; pictograms live in the world — wayfinding, safety, accessibility, public-information signage. Pictograms must be readable at distance, across cultures, by people who don't share a language. This reference covers ISO standards, design rules, and verification.

## Scope Boundary

- IN scope: ISO 7001 (public information), ISO 7010 (safety signs), AIGA Symbol Signs, ADA / accessibility pictograms, brand pictograms with cross-cultural intent, viewing-distance scaling.
- OUT of scope: UI icons (`icon`), illustrations (`illustration`), logos (`logo`), animation (`animate`), color theming (`theme`). Pixel art is out of ecosystem scope.

## Core Concepts

### Standards Map

Check the current edition and amendments of each standard at the publisher's catalog before citing it; ISO 7010 is amended regularly.

| Standard | Domain | Symbols |
|----------|--------|---------|
| ISO 7001 | Public information signs | toilet, exit, parking, transit, services |
| ISO 7010 | Safety signs | prohibition (red circle), warning (yellow triangle), mandatory (blue circle), emergency (green square), fire (red square) |
| ISO 9186 | Pictogram comprehension testing | how to verify a pictogram works |
| AIGA Symbol Signs (1974) | US public-info signs | 50 transit pictograms (free for use) |
| ADA / Section 508 | US accessibility | barrier-free, hearing loop, accessible route |
| EN ISO 7239 | Public-information conventions in Europe | parallel to ISO 7001 |
| JIS Z 8210 | Japanese public-info standard | adapts ISO 7001 with Japan-specific signs |

For wayfinding in public spaces, **start from the standard** — don't reinvent established pictograms.

### ISO 7010 Color Code

The "if it's safety, it's color-coded" rule:

| Color | Meaning | Shape |
|-------|---------|-------|
| Red | Prohibition / fire | Circle with diagonal bar |
| Yellow + black | Warning / hazard | Triangle |
| Blue | Mandatory action | Circle |
| Green | Emergency / safety equipment | Square |
| Red + white | Fire-fighting equipment | Square |

These pairings are mandatory for safety pictograms — using red for "mandatory" violates the standard and creates real-world hazard.

### ISO 9186 Comprehension Test

Pictograms must reach a comprehension benchmark before deployment:

| Tier | Comprehension % | Status |
|------|----------------|--------|
| ISO 9186 acceptance | ≥ 67% (correctly understood without label) | acceptable |
| Strong | ≥ 85% | excellent |
| Marginal | 50-67% | needs label / re-design |
| Failing | < 50% | not deployable |

Test each pictogram at 4 distances (close, medium, far, screen) and 2 luminance levels (bright, low light) before the comprehension test.

Comprehension test method:

1. 50+ participants across 3+ language / cultural groups.
2. Show pictogram in isolation.
3. Open-ended response: "what does this mean?"
4. Code responses against intended meaning.
5. Calculate comprehension rate.

### Cross-Cultural Considerations

Review every hand gesture, animal, religious symbol, body posture, utensil, and color meaning against each target region. When in doubt, lean on internationally tested standards. Custom pictograms for global audiences require multi-region testing.

### Visual Construction Rules

| Rule | Reason |
|------|--------|
| Solid silhouette over outline | Reads at distance; outlines disappear |
| One concept per pictogram | Multi-concept = ambiguous |
| Bold strokes (≥ 8% of viewbox at smallest delivery size) | Visible at 5+ m |
| Minimum size: smallest dimension ≥ 16 px UI / 50 mm physical signage | Distance-readable |
| Center-balanced composition | Eye lock |
| High-contrast (≥ 4.5:1 background) | WCAG and ISO requirement |
| No gradients | Flat fills only; gradients fail in print |
| No drop shadows | Flat-design only |
| Closed shapes | Recognition via outer silhouette |

### Viewing-Distance Scaling

A pictogram for a museum hallway differs from one in a smartphone app:

| Context | Viewing distance | Min height |
|---------|-----------------|-----------|
| Mobile UI | 30 cm | 24 dp |
| Desktop UI | 50 cm | 24 px |
| Wall sign (close) | 1-3 m | 100 mm |
| Wall sign (medium) | 3-10 m | 200 mm |
| Wall sign (far) | 10-50 m | 400-800 mm |
| Highway / runway | 100+ m | 1000 mm+ |

The same pictogram needs grid retargeting for each context — fine details vanish at distance.

### Accessibility Pictograms

Disability + accessibility iconography requires special care:

| Pictogram | Convention |
|-----------|------------|
| Wheelchair user (modern) | Accessible Icon Project's dynamic version (2009) where regulation allows it; the static ISO version where regulation requires it |
| Hearing impaired | T-coil / hearing-loop sign |
| Visual impaired | White cane silhouette |
| Service animal | Always specify guide-dog, not generic "dog" |
| Universal access | All-mobility wheelchair icon + "All access" text |

Choice matters: the modern "Accessible Icon" depicts agency and motion; the older static seated figure has been criticized as passive.

## Output Template

```yaml
pictogram_design:
  use_case: wayfinding_museum
  standards:
    primary: iso_7001
    safety: iso_7010
    accessibility: ada_section_508
  color_code:
    info: blue + white
    emergency: green + white
    fire: red + white
    warning: yellow + black + black_triangle
  grid: 100x100
  pictograms:
    - id: P-01
      concept: "accessible_route"
      style: solid
      stroke_min_pct: 8
      visual_test:
        distance_m: [1, 5, 20, 50]
        passes: yes
        luminance: [bright, low_light]
      cross_cultural_review:
        gestures: none
        animals: none
        religious: none
        passes: yes
      comprehension_iso_9186:
        participants: 60
        cultures: [en_us, ja_jp, zh_cn]
        rate: 92
        status: strong
    - id: P-02
      concept: "no_food_or_drink"
      style: solid
      color_iso7010: red_circle_with_bar
      grid: 100x100
      comprehension_rate: 88
  brand_consistency:
    matches_design_system: yes
    set_size: 18
  delivery:
    sizes: [24px, 48px, 200mm, 400mm]
    formats: [svg, eps, png_at_3_dpi_levels]
  documentation:
    usage_rules: yes
    do_dont_examples: 5
    clear_space_rule: 0.5_x_pictogram_width
```

## Anti-Patterns

- Custom safety colors — violates ISO 7010; legal / liability risk.
- Re-inventing ISO 7001 pictogram (toilet, exit) — confuses; use standard.
- Color-only differentiation — fails for color-blind users; violates WCAG 1.4.1.
- Brand pictograms applied to safety contexts — overrides ISO 7010 color code.
- Dynamic Accessible Icon used in regulatory-required signage where static ISO version is mandated — compliance risk.
- Pictograms designed at 24 px and scaled up to 200 mm — bake-in fine detail that vanishes.

## Deliverable Contract

A pictogram package is complete when:

- Standard chosen (ISO 7001 / 7010 / AIGA / ADA / brand).
- Color code matches standard for safety-critical pictograms.
- Grid established (UI 24×24 or signage 100×100).
- Each pictogram tested at 4 viewing distances.
- Cross-cultural review done.
- Comprehension test (ISO 9186) ≥ 67% per pictogram.
- Brand-consistency check passes.
- Deliverables in multiple sizes / formats.
- Usage rules documented (clear space, color, size minimum, do/don't).
