# Logo Construction

## Purpose

A logo is the most demanding SVG asset: it carries brand identity, must work at every size from favicon to billboard, must survive monochrome reproduction, and must respect type licenses. This reference covers logo classification, typographic construction, clear-space and minimum-size rules, and the canonical delivery package.

## Scope Boundary

- IN scope: logo classification, wordmark / monogram / lockup construction, type-license verification, clear-space and min-size, monochrome / single-color variants, social-card / favicon / Open Graph variants, file-format delivery package.
- OUT of scope: full brand identity / system (delegate to `vision`), illustrative mascots (`illustration`), pictograms (`pictogram`), animation (`animate`), color theming details (`theme`), printed materials beyond logo specs (delegate to print partner).

## Core Concepts

### Logo Classification

Classes: wordmark, lettermark/monogram, brandmark, combination, lockup, emblem, responsive.

Pick class based on: name length, market crowding, scalability requirement, brand stage.

### Typographic Construction

For wordmarks / monograms, type choice is the logo. Kern every pair by hand and space optically; auto-kerning is not accepted for a logo.

Common license traps (read the current EULA for every face):

- Many free fonts (Google Fonts / OFL, etc.) actually **permit** logo use under OFL — but the OFL **prohibits selling the font itself**. Verify the specific font's RFN (Reserved Font Name) clause. Some Google Fonts ship under Apache 2.0 (no logo restriction).
- Adobe Fonts: [a logo made with its fonts can be registered as a trademark](https://helpx.adobe.com/ca/fonts/web/font-licensing/font-licensing.html); the typeface design itself cannot. Fonts installed under another desktop license follow that license.
- MyFonts / Fontspring / Monotype: read the EULA — desktop license covers some uses, "extended" or "logo" license required for trademark filing.
- Custom commission resolves licensing only if the contract assigns the rights; AI-typeface tools (e.g., Monotype Font Studio) blur authorship/licensing — confirm explicit grant of rights for trademark use.

### Clear-Space Rule

Every logo needs a **clear-space margin** — space around the mark where no other element can encroach. Express it relative to the mark: `0.5 × cap height`, `1 × symbol width`, or `2` brand-grid units.

Document in the style guide with a visual diagram. Clear-space violations are the #1 brand misuse.

### Minimum Size

Every logo has a **minimum reproducible size** below which it should never appear.

| Variant | Minimum |
|---------|---------|
| Full color logo | 24 px digital / 1 cm print |
| Monochrome | 16 px digital / 0.5 cm print |
| Favicon | 16 px or 32 px (special simplified variant if needed) |
| App icon | 1024 × 1024 px master, 16 px minimum render |

Below minimum, design a **reduced variant** (often the symbol-only, mono, or simplified version).

### Color Variants

A logo needs at least 5 color variants:

| Variant | Use |
|---------|-----|
| Primary (full color) | Brand-default applications |
| Single-color (brand color) | Print constraints, embossed |
| Mono black | Newspaper, print-on-demand, fax |
| Mono white | Dark backgrounds, photo overlays |
| Knock-out | Reversed for embossing / die-cut |

Verify each at minimum size. Single-color often requires re-design (gradients flatten, multi-color symbols collapse).

### Lockups

Consider horizontal, stacked, symbol-only, wordmark-only, with-tagline, and sub-brand lockups.

Spec each: alignment, gap, kerning relationship, official scale ratio.

### Asset Delivery Package

A complete logo package:

| File | Purpose |
|------|---------|
| `logo.svg` | Master vector |
| `logo-mono-black.svg` | Single-color black |
| `logo-mono-white.svg` | Single-color white |
| `logo-dark.svg` | Optimized for dark backgrounds |
| `logo@1x.png`, `@2x.png`, `@3x.png` | Raster fallbacks |
| `favicon.svg`, `favicon-16.png`, `favicon-32.png`, `favicon-192.png` | Browser tab |
| `apple-touch-icon-180.png` | iOS home screen |
| `og-image.png` (1200×630) | Open Graph / social cards |
| `twitter-card.png` (1200×600) | X / Twitter |
| `app-icon-1024.png` | iOS / Android master |
| `style-guide.pdf` or `brand.html` | Usage rules |

For business documents: also `.eps` (print partner), `.ai` (designer source), `.pdf` (vector reference).

### Type Outlining

For SVG delivery: convert all type to outlines (paths).

Keep an editable source file (Illustrator / Figma) with live type for future modifications. Never deliver a logo as live type unless the recipient has signed a font license.

### Trademark Considerations

Once a logo is used commercially:

| Concern | Action |
|---------|--------|
| Registration eligibility | Distinctive enough? Not generic? Search USPTO / JPO / EUIPO. |
| Type license | Confirm logo-use coverage in font EULA (not just desktop / web). |
| Color trademark | Possible but rare (UPS brown, Tiffany blue). |
| Sound mark / motion | Separate filings if used. |
| ™ vs ® | Use ™ before registration; ® only after granted. |
| Renewal | 10-year cycles in most jurisdictions. |

For commercially serious logos, engage a trademark attorney before public launch.

## Output Template

```yaml
logo_construction:
  brand: "Aether Inc."
  class: combination
  symbol: abstract_shield
  wordmark:
    typeface: "Custom commission, based on Söhne Breit"
    license: custom_commercial_perpetual
    type_outlined: yes
  grid: cap_height_grid
  clear_space:
    rule: "0.5 × cap height on all sides"
    diagram_in_style_guide: yes
  minimum_size:
    full_color_digital_px: 24
    full_color_print_cm: 1.0
    monochrome_digital_px: 16
    monochrome_print_cm: 0.5
  variants:
    - primary_full_color
    - mono_black
    - mono_white
    - knock_out
    - dark_background_optimized
  lockups:
    - horizontal: symbol_left_wordmark_right
    - stacked: symbol_top_wordmark_bottom
    - symbol_only: favicon_app_icon
    - wordmark_only: hero_typography
    - with_tagline: marketing_materials
  delivery_package:
    svg: [logo, mono-black, mono-white, dark]
    png_dpi: [1x, 2x, 3x]
    favicon: [svg, 16, 32, 192, 512]
    apple_touch_icon: 180
    og_image: 1200x630
    twitter_card: 1200x600
    app_icon: 1024
    eps_for_print: yes
    ai_source: yes
  trademark:
    filing_planned: yes
    jurisdictions: [us, jp, eu]
    attorney_engaged: yes
  style_guide:
    do_dont_examples: 10
    clear_space_visual: yes
    co_branding_rules: yes
  version: v1.0
  versioning_cadence: review_quarterly
```

## Anti-Patterns

- Multi-color symbol that doesn't survive monochrome reduction.
- Favicon as scaled-down full logo — illegible at 16 px.
- Using ® before trademark grant — false claim risk.
- Gradient logo without flat fallback — breaks in single-color contexts.
- Using a stock symbol from icon library as logo — attribution / uniqueness risk.
- Logo design done by AI without human verification + license clearance — current AI image tools don't guarantee uniqueness or rights.

## Deliverable Contract

A logo construction package is complete when:

- Class chosen and rationale documented.
- Type license covers logo / trademark use.
- Construction grid documented (cap height, square, or radial).
- Master vector with type outlined.
- Clear-space + min-size rules with diagrams.
- 5+ color variants delivered.
- All required lockups built.
- Tested at scale extremes (16 px and large).
- Full delivery package generated (SVG / PNG / favicon / OG / app icon / EPS / AI).
- Style guide section authored with do / don't examples.
- (Commercial) trademark filing plan + attorney engaged.
- Version + cadence documented.
