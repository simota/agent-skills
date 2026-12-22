# Design Trends & AI Tools Integration

Purpose: Use this file when the task involves trend selection, trend risk, or AI-assisted design workflows.

Contents:
- Visual trend risk buckets
- AI interface patterns
- Trend-application rules
- AI tool guardrails

## Visual Trends

| Trend | Risk | Best For |
|-------|------|----------|
| Dark Mode | Low | all products |
| Micro-animations | Low | interactive elements |
| AI-Native Interfaces | Low | AI-powered products |
| Variable Fonts | Low | all products |
| Adaptive UI | Low | personalized apps |
| Bento Grid | Medium | dashboards, portfolios |
| Glassmorphism 2.0 | Medium | overlays, cards |
| Spatial Design | Medium | XR-oriented products |
| Sustainable Design | Medium | eco-conscious brands |
| Neo-Brutalism | High | creative or tech brands only |
| Ambient Computing | Medium | Smart home / zero-UI scenarios only |
| Agentic UX | Low | AI-first products with autonomous task delegation |
| Calm UI / Cognitive Clarity | Low | any product where trust matters more than sensory richness |
| Adaptive Design Systems | Low | expert/beginner modes, context-aware density |
| Multi-modal Input | Medium | input-mode-agnostic components (touch/voice/keyboard/gesture) |

### Calm UI Design Principles

1. Cognitive Clarity > Sensory Richness: Every visual element must serve comprehension, not decoration
2. Functional Minimalism: Distinct from decorative minimalism: restrained palette, clear primary action, generous whitespace
3. Trust Through Calm: Users arrive with calibrated skepticism from AI failures (NN/g State of UX 2026) — earn trust through clarity, not urgency
4. Quiet Interfaces: Reduce notification noise, minimize competing CTAs, let content hierarchy guide attention

## AI Interface Patterns

| Pattern | Use |
|---------|-----|
| `Chat-First` | AI assistants and search |
| `Inline Suggestions` | editors and forms |
| `Progressive Disclosure` | complex workflows |
| `Confidence Indicators` | AI-generated output |
| `Regeneration UI` | generative tools |
| `Proposal Cards` | turnkey AI proposals the user validates |
| `Ambient Indicators` | passive status without explicit interaction |

## Trend Application Rules

`Apply confidently`
- dark mode support
- micro-animations in the `100-300ms` range
- variable fonts
- adaptive layouts

`Apply carefully`
- glassmorphism
- spatial depth
- bento layouts
- oversized typography
- sustainable-design aesthetics

`Apply sparingly`
- neo-brutalism
- kinetic typography
- extreme minimalism
- heavy 3D

Before applying any trend:
- [ ] Brand fit is explicit
- [ ] Target users are likely to expect it
- [ ] `WCAG 2.2 AA` can still be met
- [ ] Performance cost is acceptable
- [ ] The pattern should age well for `2-3 years`

## Design Paradigm Knowledge Base

### Spatial Computing UX (visionOS / XR)

Design principles for immersive interfaces:

| Principle | Description |
|-----------|-------------|
| Z-Axis Layering | Content organized in depth layers (near/mid/far). Primary actions in near field, context in far field |
| Gaze-Based Interaction | Eyes select, hands confirm. Highlight on gaze hover, commit on pinch. Never require sustained gaze >2s |
| Ergonomic Zones | Comfortable interaction zone: 1-2m distance, ±30° vertical, ±60° horizontal from center |
| Spatial Audio Feedback | Sound localized to UI element position. Provides confirmation without visual attention |
| Window Management | Windows float in space. Users arrange spatially. Respect user's spatial memory |
| Passthrough Integration | Blend digital and physical. Respect real-world lighting and shadows |

Design rule: Start with 2D flat design, add depth only where it communicates hierarchy. Spatial design is not 3D decoration; it is information architecture in the z-axis.

### AI-Native Interface Design Philosophy

New UI Patterns replacing traditional paradigms:

| Old Pattern | New Pattern | What Changes |
|-------------|-------------|--------------|
| Forms | Intent Canvas | Accept messy input, deliver structured interpretation |
| Confirmation Dialog | Negotiation | Human and agent co-create the plan |
| Progress Indicator | Narrative | System explains what it's doing as a story |
| Hard Failure | Graceful Escalation | Soften boundaries, provide escalation paths |

Autonomy Dial: meta-control allowing users to dynamically adjust agent autonomy level. Not a binary copilot/autopilot; a continuous slider.

"Nudge, don't nag": The meta-principle: prompt helpfully without being intrusive.

The spectrum from tool to agent:

| Level | Pattern | User Control | Example |
|-------|---------|-------------|---------|
| L1 Autocomplete | Inline suggestion | Full | GitHub Copilot ghost text |
| L2 Copilot | Side-panel assistant | High | ChatGPT sidebar |
| L3 Agent | Proposal → approve | Medium | Devin, Cursor Agent |
| L4 Autopilot | Autonomous with guardrails | Low | Self-driving CI/CD |

Key design tensions:
- Confidence visualization: Show AI certainty (progress bars, probability badges, "I'm not sure" indicators). Never present uncertain output as certain.
- Intent Preview: Before any autonomous action, show what will happen and let user approve/edit/cancel.
- Graceful degradation: When AI fails, fall back to the manual workflow. Never dead-end.
- Explanation affordance: Every AI output should have a "why?" path available (not mandatory, but accessible).

### Anti-Design & Neo-Brutalism 2.0

Not chaos: intentional rule-breaking with purpose:

| Element | Convention | Neo-Brutalism |
|---------|-----------|---------------|
| Typography | System fonts, 16px body | Monospace, oversized, mixed weights |
| Color | Brand palette, 60-30-10 | Harsh contrast, neon accents, black borders |
| Layout | Symmetric grid, consistent spacing | Asymmetric, overlapping, visible grid lines |
| Imagery | Polished photos, illustrations | Raw screenshots, brutalist photography, ASCII art |
| Borders | Subtle or none | Thick (2-4px) black borders on everything |

When to use: Developer tools, creative agencies, counter-cultural brands, personal portfolios. Never: Healthcare, finance, government, accessibility-critical products.

### Reward and Rendering Rules

- Use reward mechanisms to reinforce user goals (progress toward their objective), not platform goals (engagement metrics).
- Dark palettes: never pure `#000000` (use `#0A0A0A+`), reduce accent saturation, keep `4.5:1` for body text.
- Design tokens an AI will consume carry `intent`, `usage`, and `constraints` next to `value`.

## AI Tool Guardrails

| Tool class | Best For | Guardrail |
|------|----------|-----------|
| Design-tool AI (Figma AI / Make, MCP) | layout exploration, token scanning | sync tokens through MCP; review for brand, tokens, and a11y |
| UI code generators (v0, Claude Artifacts) | component scaffolding, concepts | route through `Forge`, then production agents; never direct to production |
| Image models (Firefly, Midjourney, DALL-E) | moodboards and assets | check brand fit, licensing, and training-data policy |

## AI Tool Best Practices

Generate in batches (10-15 options per direction), not one at a time.
Review batches against brand guardrails before selecting 3-5 for refinement.

Commercial safety checklist:
- Private model training enabled (designs stay yours)
- Watermark detection reviewed
- Style locking active for brand-critical work
- "Private Generation" mode enabled for IP-sensitive assets

Do NOT use AI generation as final authority for:
- Production code
- Brand-critical identity work
- Accessibility-sensitive components
- Performance-critical implementations

Use AI generation for:
- initial concept exploration with `3+` variations
- moodboards
- layout alternatives
- placeholder assets
