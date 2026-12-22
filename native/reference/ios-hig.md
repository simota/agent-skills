# iOS Human Interface Guidelines (HIG)

HIG adoption contract for the Native skill. Component-to-SwiftUI mappings, text-style sizes and pattern lists are model-known; for canonical wording fetch <https://developer.apple.com/design/human-interface-guidelines/>.

## 1. Liquid Glass (iOS 26 and later)

A system-wide translucent material for navigation chrome, shared by iOS, iPadOS, macOS, watchOS, tvOS and visionOS.

### Where to apply (`.glassEffect()` allowed)

- **Tab bars** — floating capsule; 2-5 tabs; search may render as a separate island
- **Navigation bars**, **toolbars**, **sheets / popovers**
- **Alerts** — system-rendered, no opt-in needed
- **Floating buttons / controls** — when they sit above content as navigation chrome

### Where NOT to apply

- **Content layers**: lists, tables, cards, body text, media. Liquid Glass on content destroys legibility.
- **Static cells**: list rows look essentially unchanged from prior iOS.
- **Backgrounds**: full-screen Liquid Glass is reserved for the system. App backgrounds stay opaque.

### Critical rules

- **Hierarchy through depth, not contrast** — importance is communicated via translucency, refraction, and depth, not via color saturation or size deltas.
- **Standard SwiftUI components adopt Liquid Glass on recompile.** Do not force-opacify them to hide the effect.
- **Adapt content, not chrome.** If Liquid Glass over content looks wrong, change the content layout (more padding, opaque background sections).
- **No opt-out when building for iOS 27 or later**: the system ignores `UIDesignRequiresCompatibility` ([Apple](https://developer.apple.com/documentation/bundleresources/information-property-list/uidesignrequirescompatibility)). It works only for builds made with the iOS 26 SDK.
- Respect `accessibilityReduceTransparency` and Increase Contrast; standard components do so automatically, custom views need checking.

### Fallback (iOS 17/18)

- Standard `Material` (`.regularMaterial`, `.thinMaterial`).
- Avoid `if #available(iOS 26, *)` branching per call site; design the component once and let the system render appropriately.

### Icon variants (Icon Composer)

Supply light, dark, tinted and clear appearances, exported from one Icon Composer source.

## 2. Foundations

### Color

Semantic colors first; asset-catalog sets provide light and dark, plus High Contrast where contrast falls below WCAG AA. Never signal by color alone — it also breaks tinted icon mode.

### Typography

Dynamic Type is mandatory: text styles (`.font(.body)`), never `.font(.system(size: 17))`.

### Layout

- **Touch target minimum: 44×44 points.**
- `.ignoresSafeArea()` only for full-bleed media.
- Content extends behind translucent chrome; design backgrounds to look coherent under blurred glass.

### Motion

Honor Reduce Motion with cross-fades. Prefer the `.smooth` / `.snappy` / `.bouncy` presets over hand-tuned springs.

### Accessibility

- VoiceOver label on every interactive element; WCAG AA contrast; logical focus order.
- Honor Reduce Transparency, Increase Contrast and Differentiate Without Color.
- EU Accessibility Act (EN 301 549) conformance applies from 2025-06-28.

### Inclusion

Copy goes to `Polyglot` for inclusive-language and localization review.

### Privacy

- Required Reasons declarations in `PrivacyInfo.xcprivacy`; soft pre-prompt before the system dialog, because the first denial is sticky.
- Request the smallest permission scope, in context. Hand off to `Cloak`; detail in `reference/store-compliance.md`.

## 3. Pattern Rules

- Modals: reserve for self-contained, must-complete tasks; always provide a cancel path; default to `.sheet`, and use `.fullScreenCover` only when truly full-screen; avoid forcing `.large` detents for short forms.
- Onboarding: 3-5 screens maximum, skip-by-default.
- Haptics confirm; they are never ambient or decorative.
- `ShareLink` for system data types — never a custom share UI.
- Live Activities: max 8h active + 4h stale, ~4KB payload, never marketing (`reference/push-notifications.md`).

## 4. Scope

iPadOS follows this file with multi-column layouts. macOS divergence → `reference/mac-hig.md`. watchOS, tvOS and visionOS are out of scope unless explicitly requested. SDK deadlines → `reference/modern-stack.md` § OS version / performance baseline.
