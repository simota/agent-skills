# WCAG 2.2 and Inclusive Design

Purpose: Capture WCAG 2.2 additions, common accessibility violations, inclusive-design rules, and verification steps. The WCAG 2.1 AA rules underneath (contrast, keyboard, names, status messages) are model-known and still apply.

## Contents

- WCAG 2.2 additions
- AV anti-patterns
- Semantic HTML first
- Focus management
- Accessible authentication
- Reduced motion and inclusion
- Theme choice
- Testing
- WCAG 3.0 status
- Calm UI evaluation

## WCAG 2.2 Additions

| Level | Criterion | Practical impact |
|-------|-----------|------------------|
| AA | `2.4.11` Focus Not Obscured (Minimum) | sticky UI must not fully hide the focused element |
| A | `3.2.6` Consistent Help | help access stays in a predictable place |
| A | `3.3.7` Redundant Entry | do not force the same information twice in one session |
| AAA | `2.4.12` Focus Not Obscured (Enhanced) | focused elements should stay fully visible |
| AAA | `2.4.13` Focus Appearance | ≥ 2px perimeter and ≥ 3:1 change of contrast; Palette applies it as a default although AA does not require it |
| AA | `2.5.7` Dragging Movements | provide non-drag alternatives |
| AA | `2.5.8` Target Size (Minimum) | tap target minimum `24x24px` |
| AA | `3.3.8` Accessible Authentication (Minimum) | do not require cognitive tests |
| AAA | `3.3.9` Accessible Authentication (Enhanced) | no object- or content-recognition exception either |

## AV Anti-Patterns

| ID | Anti-pattern | Fix |
|----|--------------|-----|
| `AV-01` | div-as-button | use `<button>` |
| `AV-02` | placeholder-only labels | add persistent labels |
| `AV-03` | color-only error state | add text or icons |
| `AV-04` | sticky UI obscures focus | add `scroll-padding` and focus visibility handling |
| `AV-05` | drag-only interaction | add button or keyboard alternative |
| `AV-06` | ARIA overuse | prefer semantic HTML first |
| `AV-07` | small touch targets | enforce `24x24px` minimum, `44x44px` preferred |
| `AV-08` | overlay-widget dependency | fix the product code itself |

## Focus Management

- protect focused elements from sticky-header overlap
- maintain clear `:focus-visible` styling
- support keyboard alternatives for drag and reorder interactions
- avoid redundant entry across multi-step forms

## Accessible Authentication

Avoid:

- text or puzzle CAPTCHA
- blocking password-manager paste
- OTP flows that require manual entry only

Prefer:

- passkeys or WebAuthn
- magic links
- password-manager-compatible autocomplete
- `autocomplete="one-time-code"` for OTP

## Reduced Motion And Inclusion

- respect `prefers-reduced-motion`
- pause auto-motion by default for reduced-motion users
- keep inclusive alternatives for animation-heavy or drag-heavy interactions

## Theme Choice

- Support Light, Dark, and System (default); apply the stored preference before first paint.
- Remap semantic tokens explicitly instead of inverting colors, and test focus rings and error states in both schemes.

## Testing

Run both automated checks (axe, lint) and manual checks for keyboard, focus, announcements, and zoom/reflow. Automated checks alone never support a conformance claim.

## WCAG 3.0 Status

- Working Draft, last updated 2026-09-10. W3C publishes no completion date and expects it to take a few more years ([introduction](https://www.w3.org/WAI/standards-guidelines/wcag/wcag3-intro/)).
- In the current model, conformance means meeting all Core Requirements. Bronze, Silver, and Gold are reporting tiers above conformance, with counts still undecided. The draft has no 0-4 scoring ([explainer](https://www.w3.org/TR/2026/DNOTE-wcag-3.0-explainer-20260910/)).
- APCA contrast was removed from the draft in July 2023. Keep WCAG 2.2 AA contrast ratios (4.5:1 normal text, 3:1 large text or UI components).
- Do not design for WCAG 3.0 compliance. Treat it as a signal that cognitive accessibility and testing with disabled users gain weight.

### Popover Rule

Use native `popover` for non-modal content (menus, info panels) and `<dialog>` for modal content before writing custom ARIA. `popover` gives light dismiss, Esc, and focus return; it does not add a role or trap focus.

### Calm UI Evaluation Framework

Evaluate interfaces for cognitive clarity using these axes:

| Axis | Metric | Target |
|------|--------|--------|
| Information Density | Content elements per viewport | ≤7 primary items (craft default, not Miller's Law — see note) |
| Visual Noise | Decorative vs functional elements ratio | ≥80% functional |
| Operation Steps | Clicks/taps to complete primary task | ≤3 for core flows |
| Attention Load | Competing CTAs per viewport | 1 primary, ≤1 secondary |
| Animation Load | Simultaneous motion elements | ≤2 per viewport |

**Red flags**: Auto-playing carousels, notification badges on >3 items, competing urgency signals, decorative parallax on mobile.

> **Density target caveat.** The ≤7 figure is a craft default, not a research finding. Miller
> measured recall span and Cowan revised it down to ~4; neither bounds how many options may be
> visible on screen, because a visible list is recognition, not recall
> (`_common/PROPORTION_AND_SPACING.md` § Cognitive-capacity numbers). Density is legitimately
> higher for expert monitoring and comparison surfaces when columns, units, freshness, and a
> keyboard path are stable. Never fail a dense dashboard on the count alone — fail it on scanning
> cost, unstable ordering, or missing hierarchy.

---

## Litigation Trends (SKILL.md excerpt)

- Digital accessibility litigation is accelerating — 5,000+ lawsuits filed in 2025 (~20% increase over 2024), with demand letter settlements $1K–$25K and court judgments averaging $75K (UsableNet 2026).

## Component-Level Remediation (SKILL.md excerpt)

- Fix accessibility at the design-system component level, not per-instance — 45% of 2025 federal ADA filings targeted previously-sued companies (UsableNet 2026), showing instance-level patches fail to prevent recurrence. Inaccessible buttons, modals, or form controls in a shared component propagate failures across every consuming page.

## Overlay Tools Are Not Remediation (SKILL.md excerpt)

- Never rely on accessibility overlay tools as a substitute for genuine remediation — FTC settled with accessiBe for $1M (April 2025) over misleading compliance claims; 22.6% of H1 2025 ADA lawsuits (456 cases) targeted sites with overlays installed, as overlays signal awareness of obligations while failing to remediate (Accessibility.build 2026).

## Trigger Detail (SKILL.md excerpt)

- Use Palette for EAA / ADA Title II compliance readiness — audit against EN 301 549 (EU) or WCAG 2.1 AA (US Title II) and identify gaps. EAA has been enforced since 2025-06-28. DOJ extended the Title II compliance dates by one year: April 2027 for populations of 50,000 or more, April 2028 for smaller entities ([Federal Register 2026-07663](https://www.federalregister.gov/documents/2026/04/20/2026-07663/extension-of-compliance-dates-for-nondiscrimination-on-the-basis-of-disability-accessibility-of-web)). eCommerce faces highest litigation risk (70% of 2025 ADA lawsuits targeted e-commerce; UsableNet 2025).

- Use Palette for agentic AI interface review — evaluate Intent Preview (pre-action consent), Explainable Rationale, Confidence Signals, Action Audit & Undo, and Escalation Pathways for autonomous agent UIs (Smashing Magazine 2026).
