# Dark Mode

Purpose: Use this reference when implementing dark mode, choosing a theme strategy, adapting colors and elevation, or auditing a dark theme that feels harsh, inaccessible, visually noisy, or structurally inconsistent.

## Contents

- Anti-patterns
- Contrast and glare targets
- Implementation strategy
- Edge cases to verify
- Verification report format

## Anti-Patterns

| ID | Anti-pattern | Signal | Correction |
|----|--------------|--------|-----------|
| `DM-01` | Pure black surfaces | Background uses `#000000` | Use dark gray such as `#121212+` |
| `DM-02` | Insufficient contrast | Text fails WCAG AA | Enforce `4.5:1` for text and `3:1` for large text |
| `DM-03` | Over-saturated accents | Light-mode accent copied directly to dark mode | Reduce saturation or chroma by `10-20%` and raise lightness when needed; keep the hue angle |
| `DM-04` | Broken elevation | Surfaces look flat or indistinguishable | Express elevation through surface steps (`Surface-0` darkest to `Surface-3` lightest), not brighter shadows |
| `DM-05` | Unadapted imagery | Light-background assets glow on dark screens | Provide dark variants or soften backgrounds |
| `DM-06` | Forced dark mode | User cannot choose theme | Offer `System / Light / Dark`; listen to the system preference only in `System` |
| `DM-07` | Invisible focus | Focus rings disappear in dark mode | Tokenize focus colors per theme |

## Contrast And Glare Targets

| UI role | Requirement |
|--------|-------------|
| Body text, links, actions, status text | `4.5:1+` |
| Large text | `3:1+` |

- Comfortable contrast often falls around `7:1-12:1`; values `15:1+` can feel harsher than necessary on dark surfaces.
- Background: `#121212-#1E1E1E`. Primary body text: `#E0E0E0-#F5F5F5`.
- Body text size: `min 16px`; letter-spacing `0.01-0.02em` when needed for legibility.
- In oklch, use lightness `≥ 0.8` behind black text and `≤ 0.3` behind white text, then measure the contrast.
- Do not rely on color alone for meaning.

## Implementation Strategy

| Situation | Strategy |
|-----------|----------|
| Most projects, explicit toggle | CSS custom properties remapped under `[data-theme="dark"]` |
| Follows the system setting only | `prefers-color-scheme` |
| Simple light/dark pairs only | `light-dark()`; it replaces duplicated media-query blocks |
| Project already uses Tailwind `dark:` | Keep that variant |
| 3+ themes or brand variants | DTCG modes with `.resolver.json`, not `light-dark()` |

- Set `color-scheme` in every strategy: native controls follow it, and without `color-scheme: light dark` on `:root`, `light-dark()` always returns the light value.
- Use shadow or surface elevation tokens, never hardcoded shadow values (`elevation-tokens.md`).
- Keep semantic roles stable across themes; remap semantics, never component code.

## Edge Cases To Verify

- Form controls, scrollbars, code blocks, syntax highlighting
- Charts and data visualization
- Modal backdrops and layered surfaces
- Empty, loading, error, success, and disabled states
- Logos and icons on dark surfaces

## Dark Mode Verification Report Format

```md
### Dark Mode Verification: [Component]
- Status:
- Checklist passed:
- Strategy:
- Text contrast:
- Large text contrast:
- Focus visibility:
- Surface hierarchy:
- Image/icon adaptation:
- Edge cases checked:
- Issues:
- Recommendation:
```
