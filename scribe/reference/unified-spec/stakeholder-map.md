# Stakeholder Map Reference

Purpose: Map stakeholders on a Power × Interest grid, assign an engagement mode per quadrant, and design communication cadence and information-flow patterns. Scribe uses this to anchor the L0 Vision audience and to drive communication plans for L1-L3 review cycles.

## Scope Boundary

- **scribe `unified stakeholder`**: Power/Interest grid + engagement design (this document).
- **scribe `unified vision` (elsewhere)**: L0 Vision Block — stakeholder map informs the audience section.
- **scribe `unified raci` (elsewhere)**: Per-item responsibility assignment (different question).
- **cast (elsewhere)**: User personas. Stakeholder ≠ user; an admin, a regulator, a vendor, a board member are stakeholders but not users.
- **saga (elsewhere)**: Narrative for external audiences.
- **Magi (elsewhere)**: Multi-perspective arbitration.

## Mendelow Power × Interest Grid

### Four quadrants

| Quadrant | Characteristics | Engagement mode |
|----------|-----------------|-----------------|
| **Manage Closely** (high power, high interest) | Decision-makers who care | Deep involvement, co-creation, weekly touchpoints |
| **Keep Satisfied** (high power, low interest) | Executives, compliance, legal — rubber-stamp when happy | Concise updates, headline-level only, avoid surprises |
| **Keep Informed** (low power, high interest) | Users, champions, power users | Regular updates, include them in feedback loops |
| **Monitor** (low power, low interest) | Tangential teams, occasional users | Minimal communication, notify on launch |

## Identification Workflow

```
LIST         →  enumerate every party that influences or is influenced
             →  internal: teams, functions, execs, board
             →  external: customers, vendors, regulators, partners
             →  silent: future users, legal/ethics, underrepresented

SCORE        →  power: can they block / accelerate / shape outcome? (1-5)
             →  interest: how directly does it affect their work? (1-5)

POSITION     →  place on 2x2 grid by median score cutoff
             →  watch for quadrant ties → tiebreak by recent activity

ENGAGE       →  assign engagement mode per stakeholder
             →  define information artifact (memo, demo, dashboard)
             →  define cadence (weekly / biweekly / monthly / at-milestone)

LOOP         →  reassess each quarter (positions change)
             →  new stakeholders enter; power shifts
```

## Dynamics and Information Flow

- Name coalitions (move together), blockers (single veto), champions, silent stakeholders (affected but absent), and proxies. Every silent stakeholder needs a surrogate.
- Surface blockers in discovery, not at a milestone, and pre-define escalation for conflicts.
- Choose exactly one dominant pattern per high-power stakeholder: top-down summary, bottom-up signal, peer bridge, gate-and-review, dashboard pull, or milestone push.
- A stakeholder is not a user: users get research and personas, stakeholders get engagement plans.

## Engagement Mode Matrix

| Quadrant | Artifact | Cadence | Owner |
|----------|----------|---------|-------|
| Manage Closely | Working sessions, draft specs, demos | Weekly | PM + Lead |
| Keep Satisfied | Executive summary, dashboard, status email | Biweekly / monthly | PM |
| Keep Informed | Release notes, community posts, office hours | At milestone | DevRel / Marketing |
| Monitor | FYI channel post, release note link | At launch | Auto |

## Output Template

```markdown
## Stakeholder Map: [Project / Feature]

### Stakeholder Inventory
| Stakeholder | Power (1-5) | Interest (1-5) | Quadrant | Role (D/A/C/I) |
|-------------|-------------|----------------|----------|----------------|
| [name/role] | [n] | [n] | [quadrant] | [role] |
| ... | ... | ... | ... | ... |

### Grid Visualization
[ASCII or Canvas handoff]

### Engagement Plan
| Quadrant | Stakeholders | Artifact | Cadence | Owner |
|----------|-------------|----------|---------|-------|
| Manage Closely | [list] | [doc type] | [freq] | [person] |
| Keep Satisfied | [list] | [doc type] | [freq] | [person] |
| Keep Informed | [list] | [doc type] | [freq] | [person] |
| Monitor | [list] | [doc type] | [freq] | [person] |

### Dynamics
- **Coalitions**: [...]
- **Blockers**: [...]
- **Champions**: [...]
- **Silent**: [...] — how surfaced in decisions

### Information Flow
| Stakeholder | Dominant pattern | Why |
|-------------|------------------|-----|
| [name] | [pattern] | [reason] |

### Risks
- [ ] Blocker identified with mitigation plan
- [ ] Silent stakeholders have a surrogate or representative
- [ ] Executive Keep-Satisfied group has pre-agreed surprise policy
- [ ] Cadence feasible with team bandwidth

### Review
- **Next reassessment**: [quarter / trigger event]

### Handoffs
- Scribe L0 Vision: audience section references this map
- Scribe `raci`: per-item responsibility assignment
- Prose: communication templates per artifact
- Canvas: visual rendering of the grid
- Scribe: formal stakeholder register document
```

## Deliverable Contract

When `stakeholder` completes, emit:

- **Stakeholder inventory** with power × interest scores.
- **Grid visualization** (ASCII or Canvas handoff).
- **Engagement plan** per quadrant (artifact, cadence, owner).
- **Dynamics** (coalitions, blockers, champions, silent).
- **Information flow pattern** per high-power stakeholder.
- **Risk check** and **review cadence**.
- **Handoffs**: Scribe L0, Scribe `raci`, Prose, Canvas, Scribe.
