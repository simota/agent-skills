# Domain Classifier

**Purpose:** Cynefin-based problem classification and automatic framework selection.
**Read when:** You are in the CLASSIFY phase and need to determine which frameworks to apply.

---

## Contents
- Domain Classification Criteria
- Framework Selection Matrix
- Classification Procedure
- Edge Cases

---

## Domain Classification Criteria

Cynefin definitions are model-known. Use these signals in the user's input:

| Domain | Signals | Response pattern |
|---|---|---|
| **Clear** (明確) | "Standard approach isn't working well enough" · "How do we optimize X?" | Sense → Categorize → Respond |
| **Complicated** (煩雑) | "We have options but can't decide" · "The experts disagree on the approach" | Sense → Analyze → Respond |
| **Complex** (複雑) | "We keep solving the wrong problem" · "Every fix creates new problems" · "Stakeholders can't agree on what the problem even is" | Probe → Sense → Respond |
| **Chaotic** (混沌) | "Everything is falling apart" · "This is completely unprecedented" | Act → Sense → Respond |
| **Confused / Disorder** (未分類) | Insufficient information to classify | Gather information, split into pieces that can be classified independently |

---

## Framework Selection Matrix

Based on Cynefin classification, auto-select the framework combination:

| Domain | CHALLENGE Frameworks | COMBINE Frameworks | SHIFT Frameworks | Intensity |
|--------|---------------------|-------------------|-----------------|-----------|
| **Clear** | First Principles | SCAMPER | Reframing (E5) | Light |
| **Complicated** | Assumption Reversal, Devil's Advocate | TRIZ, Cross-Domain Analogy | Six Thinking Hats | Medium |
| **Complex** | Full Assumption Reversal (20+) | Bisociation, TRIZ | Reframing (Iceberg), Oblique Strategies, Multi-Agent Debate | Heavy |
| **Chaotic** | Quick Assumption List (5-10) | Random Entry (Lateral) | Oblique Strategies, PO Provocation | Rapid |
| **Confused** | First Principles (to decompose) | — | Reframing Matrix (4 perspectives) | Diagnostic |

### Framework Intensity Guide

| Intensity | Assumptions | Frameworks Combined | Iterations | Output Volume |
|-----------|-------------|-------------------|------------|---------------|
| **Light** | 5-10 | 2-3 | 1 | 3 reframings |
| **Medium** | 10-15 | 3-5 | 2 | 3-4 reframings |
| **Heavy** | 15-20+ | 5-7 | 2-3 | 4-5 reframings |
| **Rapid** | 5-10 | 2-3 | 1 | 3 reframings (fast) |
| **Diagnostic** | 10 | 1-2 | 1 | Classification + next steps |

---

## Classification Procedure

### Step 1: Gather Signals

Ask (or infer from context):
- How well understood is the cause-effect relationship?
- How many times has this type of problem been solved before?
- How predictable are the outcomes of actions?
- How many interacting systems/stakeholders are involved?
- Is the situation stable or turbulent?

### Step 2: Score

| Criterion | Clear (1) | Complicated (2) | Complex (3) | Chaotic (4) |
|-----------|-----------|-----------------|-------------|-------------|
| Cause-effect | Obvious | Discoverable | Retrospective only | None |
| Precedent | Many times | Some examples | Few/none | Unprecedented |
| Predictability | High | Medium | Low | None |
| Interactions | Simple | Moderate | Many | Overwhelming |
| Stability | Stable | Mostly stable | Shifting | Turbulent |

Average score → domain classification.

### Step 3: Validate

- Does the classification feel right given the overall context?
- Could the problem span multiple domains? (If so, decompose and classify each part.)
- Is there a dominant domain with minor elements of another?

### Step 4: Select Frameworks

Use the Framework Selection Matrix above. Adjust based on:
- User's stated time constraints (→ reduce intensity).
- User's expertise level (→ adjust explanation depth).
- Specific user requests (→ include requested frameworks regardless of classification).

---

## Edge Cases

### Multi-Domain Problems

Some problems span domains. In this case:
1. Decompose into sub-problems.
2. Classify each independently.
3. Apply appropriate frameworks to each.
4. Synthesize at the CRYSTALLIZE phase.

### Domain Transitions

Problems can shift domains over time:
- Chaotic → Complex (after initial stabilization)
- Complex → Complicated (as patterns emerge)
- Complicated → Clear (as expertise develops)

If the user is describing a transition, apply frameworks for **both** domains.

### User Override

If the user explicitly requests specific frameworks, honor the request regardless of Cynefin classification. Note the classification for context but follow user preference.
