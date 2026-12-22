# Token Mapping (Figma Variables → W3C DTCG)

Reference for Frame's `tokens` recipe. Map Figma Variables to W3C Design Tokens Community Group (DTCG) format with mode/theme support, alias chains, and Display P3 / Oklch color preservation.

> Output target: W3C DTCG 2025.10 (stable): Format, Color, and Resolver modules at `https://www.designtokens.org/tr/2025.10/`. Check that the consumer (Tokens Studio, Style Dictionary) reads 2025.10 before handoff.

---

## 1. Discovery Workflow

```
search_design_system --includeVariables   → list Variable Collections
get_variable_defs                          → fetch Variable values, modes, aliases
```

Map Figma concepts:
- **Variable Collection** → DTCG token group (`color`, `spacing`, `typography`)
- **Mode** → context of a resolver modifier (e.g., `light`, `dark`, `brand-a`)
- **Variable Reference** → DTCG alias (`{color.brand.primary}`)
- **Variable Scope** (Color / Number / Boolean / String) → DTCG `$type`

---

## 2. Three-Tier Token Architecture

### Primitive
Raw values, no semantics. Foundation layer. A color `$value` is an object; a bare hex string is not valid in 2025.10.
```json
{
  "color": {
    "indigo": {
      "500": {
        "$type": "color",
        "$value": { "colorSpace": "srgb", "components": [0.388, 0.4, 0.945], "hex": "#6366f1" }
      }
    }
  }
}
```

### Semantic
Role-based, references primitives.
```json
{
  "color": {
    "bg": { "$type": "color", "$value": "{color.neutral.50}" },
    "fg": { "$type": "color", "$value": "{color.neutral.950}" },
    "brand": { "$type": "color", "$value": "{color.indigo.500}" }
  }
}
```

### Component
Per-component, references semantic.
```json
{
  "button": {
    "primary": {
      "background": { "$type": "color", "$value": "{color.brand}" },
      "foreground": { "$type": "color", "$value": "{color.fg-on-brand}" }
    }
  }
}
```

---

## 3. Mode / Theme Support

Each token file holds one value per token. Modes live in a resolver document (`*.resolver.json`), never as a map inside `$value`.

```json
{
  "$schema": "https://www.designtokens.org/schemas/2025.10/resolver.json",
  "version": "2025.10",
  "sets": { "base": { "sources": [{ "$ref": "base.json" }] } },
  "modifiers": {
    "theme": {
      "contexts": {
        "light": [{ "$ref": "themes/light.json" }],
        "dark": [{ "$ref": "themes/dark.json" }]
      },
      "default": "light"
    }
  },
  "resolutionOrder": [{ "$ref": "#/sets/base" }, { "$ref": "#/modifiers/theme" }]
}
```

- Use one modifier per dimension (`theme`, `brand`), not combined keys such as `brand-a-dark`.
- Map Figma Mode names to context names exactly after kebab-case normalization.
- A modifier must not reference another modifier.

## 4. Alias Resolution

### Alias chain
```
button.primary.background
  → color.brand
    → color.indigo.500
      → "#6366f1"
```

### Output

Keep the alias in `$value`. When a consumer needs the resolved value, put the value and its chain under `$extensions` with a reverse-domain key, for example `"$extensions": { "com.example.frame": { "resolved": "#6366f1" } }`. Custom `$`-prefixed properties are not part of the format.

## 5. Color Preservation (Display P3 / Oklch)

- Preserve the Figma color space: `"$value": { "colorSpace": "display-p3", "components": [0.45, 0.30, 0.95], "hex": "#6240f0" }`. The optional 6-digit `hex` is the sRGB fallback.
- Put transparency in `alpha`; an 8-digit hex is not valid.
- Always provide the sRGB fallback in CSS output.

## 6. Type Mapping

| Figma Variable Type | DTCG `$type` | Example value |
|---|---|---|
| Color | `color` | `{ colorSpace, components, alpha?, hex? }` |
| Number (px) | `dimension` | `{ value: 16, unit: "px" }` |
| Number (rem) | `dimension` | `{ value: 1, unit: "rem" }` |
| Number (raw) | `number` | `1.5` |
| String (font family) | `fontFamily` | `["Inter", "sans-serif"]` |
| String (other), Boolean | no DTCG type | keep under `$extensions` and report it |
| Composite (typography) | `typography` | `{ fontFamily, fontSize, lineHeight, fontWeight }` |
| Composite (shadow) | `shadow` | `{ offsetX, offsetY, blur, spread, color }` |

---

## 7. Output Format

### File: `tokens.json` (single file or split per collection)
```json
{
  "$schema": "https://www.designtokens.org/schemas/2025.10/format.json",
  "primitive": { ... },
  "semantic": { ... },
  "component": { ... }
}
```

### Split-file alternative
- `tokens/primitive.json`
- `tokens/semantic.json`
- `tokens/component/button.json`
- `tokens/component/input.json`

Tokens Studio plugin and Style Dictionary both consume this layout.

---

## 8. Common Pitfalls

| Pitfall | Avoidance |
|---|---|
| Skipping primitive layer (semantic refs raw values) | Always extract primitive layer; semantic always aliases primitive |
| Mode names with spaces (`Light Mode`) | Normalize to kebab-case (`light`) |
| Display P3 colors flattened to sRGB | Detect P3 in Figma, preserve `colorSpace` field |
| Composite typography exported as separate tokens | Use DTCG `$type: typography` composite |
| Alias chain not resolved → consumer can't use raw value | Include the resolved value in `$extensions` |
| Mode dimensions not documented | One named resolver modifier per dimension |
| Variable not bound to any property → still exported | Filter by usage: only export bound variables (or mark as orphan) |
| Theme name collision across collections | Namespace by collection name |
| Forgetting fallback for Display P3 | Always emit sRGB fallback |
| Alpha channel in hex (`#rrggbbaa`) misread as 8-char hex | Detect alpha; emit `alpha` in the DTCG color object |

---

## 9. Decision Walkthrough Template

```
File: ____________
Collections detected: ____
Modes per collection: ____ (e.g., {theme: light|dark})

Token tier mapping:
  Primitive count:  ____
  Semantic count:   ____
  Component count:  ____

Wide-gamut colors (P3/Oklch): ____ count
sRGB fallbacks: ✓ generated

Output:
  □ Single tokens.json
  □ Split per-collection files
  □ Alias chain resolved + included
  □ Modes expressed in *.resolver.json
  □ DTCG 2025.10 schema reference
  □ CSS custom property output (optional)
  □ Style Dictionary config (optional)

Handoff:
  □ Muse for token system maintenance
  □ Artisan for component implementation using tokens
```
