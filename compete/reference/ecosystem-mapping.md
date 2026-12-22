# Ecosystem Mapping Reference

Purpose: Use this file when Compete must analyze platform ecosystems, network effects, partnership landscapes, integration moats, or adjacent market threats.

Three lenses: **structure** (players and connections), **dynamics** (value and influence flow), **trajectory** (evolution and tipping points).

## Network Effect Classification

Classify each effect as Direct, Indirect, Data, Content, Integration, or Protocol/Standard.

### Network Effect Strength Assessment

```markdown
## Network Effect Assessment: [Company/Platform]

| Effect type | Present? | Strength (1-5) | Defensibility | Evidence |
|---|---|---|---|---|
| Direct | Y/N | | H/M/L | [evidence] |
| Indirect | Y/N | | H/M/L | [evidence] |
| Data | Y/N | | H/M/L | [evidence] |
| Content | Y/N | | H/M/L | [evidence] |
| Integration | Y/N | | H/M/L | [evidence] |
| Protocol | Y/N | | H/M/L | [evidence] |

Composite network effect score: [X/30]
Dominant effect: [type]
Vulnerability: [what could weaken the strongest effect]
```

## Platform Ecosystem Mapping

### Mapping Protocol

```markdown
## Ecosystem Map: [Platform Name]

### Core Platform
- Value proposition: [what the platform enables]
- Primary users: [who uses it directly]
- Revenue model: [how it monetizes]

### Ecosystem Layers
| Layer | Players | Role | Dependency on platform |
|---|---|---|---|
| Core product | [platform itself] | Value creation | — |
| First-party extensions | [built by platform owner] | Value expansion | High |
| Third-party integrations | [partner companies] | Ecosystem enrichment | Medium-High |
| Developer community | [independent developers] | Long-tail value | Medium |
| Complementary products | [adjacent companies] | Workflow completion | Low-Medium |
| End users | [customers] | Value consumption | Varies |

### Integration Landscape
| Integration | Type | Direction | Strategic value |
|---|---|---|---|
| [Integration A] | Native / API / Marketplace | Inbound/Outbound/Bidirectional | Critical/Important/Nice-to-have |
| [Integration B] | ... | ... | ... |

### Ecosystem Competitive Dynamics
- Platform owner power: [high/medium/low — does the platform extract or share value?]
- Multi-homing cost: [high/medium/low — how easy to use competing platforms simultaneously?]
- Disintermediation risk: [high/medium/low — can participants bypass the platform?]
```

## Partnership and Integration Analysis

### Partnership Landscape Mapping

```markdown
## Partnership Landscape: [Company Name]

### Partnership Types
| Partner | Type | Depth | Strategic value | Exclusivity |
|---|---|---|---|---|
| [Partner A] | Technology | Deep/Surface | H/M/L | Yes/No |
| [Partner B] | Distribution | Deep/Surface | H/M/L | Yes/No |
| [Partner C] | Data | Deep/Surface | H/M/L | Yes/No |

### Partnership Signals
- New partnerships announced: [list with dates]
- Partnerships dissolved: [list with dates]
- Partnership depth changes: [upgrades/downgrades]

### Integration Moat Assessment
- Total integrations: [count]
- Growth rate: [monthly/quarterly new integrations]
- Integration depth: [shallow API / deep embedded / native]
- Developer ecosystem: [SDK quality, documentation, community size]
- Marketplace health: [if applicable — listing count, review quality, revenue share]
```

## Cross-Market Subsidization Detection

### Detection Signals

| Signal | What to look for | Example |
|---|---|---|
| Below-cost pricing | Product priced lower than standalone economics justify | Google Workspace pricing vs standalone office tools |
| Aggressive free tier | Generous free tier beyond normal PLG economics | Amazon's loss-leading devices |
| Bundling acceleration | Rapid addition of features from adjacent markets | Microsoft adding Teams to Office 365 |
| Acquisition in adjacent space | Buying companies in markets they don't yet monetize | Platform acquiring complementary tools |
| Revenue mix shift | Growing revenue from adjacent market while core pricing drops | Core product becomes distribution for adjacent revenue |

### Assessment Template

```markdown
## Cross-Market Subsidization Analysis: [Company]

### Markets Operated In
| Market | Product | Pricing posture | Revenue (est) | Role |
|---|---|---|---|---|
| [Market A] | [Product] | Premium/Competitive/Below-cost | $X | Cash cow / Subsidizer |
| [Market B] | [Product] | Premium/Competitive/Below-cost | $X | Growth / Subsidized |

### Subsidy Flow
- Direction: [Market A] → subsidizes → [Market B]
- Mechanism: [bundling / free tier / cross-sell / data leverage]
- Estimated subsidy magnitude: [X]% of Market B costs covered by Market A profits
- Sustainability: [indefinite / time-limited / VC-funded]

### Competitive Implication
- Can we compete on price in the subsidized market? [Yes/No — why]
- What is our counter-strategy? [differentiate / niche / partner / match]
```

## Ecosystem Health Metrics

Use these to evaluate the vitality and trajectory of a platform ecosystem:

| Metric | Healthy | Warning | Critical |
|---|---|---|---|
| Developer growth (YoY) | `> 20%` | `0-20%` | `< 0%` (shrinking) |
| Integration count growth | `> 15%` | `0-15%` | `< 0%` |
| Third-party app quality | Improving ratings | Stable | Declining ratings |
| API breaking changes/year | `0-1` | `2-3` | `4+` |
| Partner satisfaction | High (survey/signals) | Mixed | Low / departures |
| Multi-homing rate | Low (sticky) | Rising | High (commodity) |
| Platform revenue per partner | Growing | Flat | Declining |

## Integration with Compete Workflow

Ecosystem analysis fits into the `ANALYZE` phase:
- Use during Landscape analysis when competitors operate as platforms
- Use during Strategy analysis to assess moat durability via network effects
- Use during Benchmark analysis to compare ecosystem breadth and health
- Feed ecosystem findings into Magi (`COMPETE_TO_MAGI`) for strategic simulation of platform dynamics
