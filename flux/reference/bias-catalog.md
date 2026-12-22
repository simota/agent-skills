# Bias Catalog

**Purpose:** Comprehensive cognitive bias taxonomy for AUDIT mode.
**Read when:** Executing BIAS_SCAN or DEBIASING phases.

---

## Bias Taxonomy by Category

Definitions are model-known. Scan every entry; a finding needs the detection signal below as evidence.

| Category | Bias | Detection signal |
|---|---|---|
| Decision-making | Anchoring | Decision tracks the initial estimate or first option |
| | Confirmation | Only supporting evidence cited |
| | Sunk cost | Past spend used to justify further investment |
| | Status quo | Change needs stronger justification than staying |
| | Framing effect | Decision changes when phrased as gain vs loss |
| Group | Groupthink | Unanimous agreement, no dissent recorded |
| | HIPPO | Most senior person speaks first, others align |
| | Bandwagon | "Everyone else is doing it" |
| | Authority | "Expert X says" without the evidence |
| Estimation | Planning fallacy | Past estimates consistently exceeded; best case assumed |
| | Optimism | Risk section empty or perfunctory |
| | Dunning-Kruger | High confidence in an unfamiliar domain, no acknowledged unknowns |
| | Availability | Last incident dominates the risk assessment |
| Evaluation | Survivorship | No failed-project analysis |
| | IKEA effect | Better external alternatives rejected |
| | Halo effect | Strength in X taken as strength in Y |
| | Loss aversion | Downsides weighted asymmetrically |
| | Endowment | Current solution rated higher because it is ours |
| | Recency | Last quarter/sprint dominates evaluation |
| Meta-cognitive | Bias blind spot | Biases found in others, none in this analysis |

Debiasing defaults with a fixed rule: planning fallacy → reference-class forecast plus a 50% buffer; optimism → mandatory pre-mortem (→ Omen); groupthink and HIPPO → independent written scoring before discussion; evaluation biases → commit to criteria before comparing.

---

## Bias Interaction Patterns

Biases rarely occur in isolation. Common compounds:

| Compound | Biases | Effect | Example |
|----------|--------|--------|---------|
| **Escalation Trap** | Sunk Cost + Confirmation + Optimism | Continue failing project, seeking confirming evidence while dismissing warning signs | "We're almost there" repeated for months |
| **Innovation Block** | Status Quo + IKEA Effect + Loss Aversion | Reject better external solution in favor of inferior internal one | Building custom when OSS solution exists |
| **Echo Chamber** | Groupthink + Confirmation + Authority | Team reinforces shared assumptions without external challenge | Unanimous "obvious" decisions that fail |
| **False Precision** | Anchoring + Planning Fallacy + Dunning-Kruger | Confident precise estimates in uncertain domains | "This will take exactly 3 sprints" with no basis |

---

## AUDIT Mode Procedure

### Phase 1: CLASSIFY
1. Identify the decision/plan/proposal to audit
2. Categorize: strategic / technical / resource / people / process
3. Note who is involved, what's at stake, and time pressure

### Phase 2: BIAS_SCAN
1. Walk through each bias category systematically
2. For each bias, check:
   - Is the detection signal present? (evidence)
   - How confident are we? (HIGH/MEDIUM/LOW)
   - How impactful if unaddressed? (HIGH/MEDIUM/LOW)
3. Check for compound patterns
4. Document findings with specific evidence, not speculation

### Phase 3: DEBIASING
1. For each detected bias, select the appropriate debiasing technique
2. Generate a debiased alternative framing
3. If compound pattern detected, address the root bias first
4. Propose process changes to prevent recurrence

### Phase 4: CRYSTALLIZE
1. Produce Bias Audit Report (see template below)
2. Include original decision framing vs debiased framing
3. Recommend next steps (proceed, revise, escalate to Magi)

---

## Bias Audit Report Template

```markdown
# Bias Audit Report: [Decision/Plan Name]

## Context
- **Decision:** [what is being decided]
- **Stakeholders:** [who is involved]
- **Stakes:** [what's at risk]
- **Time pressure:** [HIGH/MEDIUM/LOW]

## Detected Biases

| # | Bias | Evidence | Confidence | Impact | Debiasing |
|---|------|----------|------------|--------|-----------|
| 1 | [name] | [specific evidence] | [H/M/L] | [H/M/L] | [recommendation] |

## Compound Patterns
[If detected, describe the interaction]

## Original vs Debiased Framing

| Aspect | Original | Debiased |
|--------|----------|----------|
| [aspect] | [original framing] | [alternative framing] |

## Verdict
- **Bias severity:** [Critical / Significant / Minor / Clean]
- **Recommendation:** [Proceed / Revise / Escalate to Magi]
- **Process fix:** [suggestions to prevent recurrence]
```
