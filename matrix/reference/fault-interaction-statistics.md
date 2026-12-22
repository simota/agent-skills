# Fault Interaction Statistics

Purpose: Use this file when deciding whether `2-way`, `3-way`, `4-way`, or mixed-strength coverage is justified.

## Contents

- Interaction distributions
- Strength selection
- Escalation strategy
- Mixed strength
- Coverage targets

## Interaction Distributions

NIST-style evidence summary:

| Domain | `<=2-way` | `<=3-way` | `<=4-way` | `<=5-way` | `<=6-way` |
|---|---:|---:|---:|---:|---:|
| Medical devices | `97%` | `99%` | `100%` | - | - |
| Browsers | `70%` | `90%` | `95%` | `99%` | `100%` |
| Servers | `76%` | `95%` | `99%` | `100%` | - |
| General software | `70-95%` | `90-99%` | `97-100%` | - | - |

Operational takeaway:

- `2-way` is enough for many normal systems.
- `3-way+` is justified once history, regulation, or criticality says pairwise is insufficient.

## Strength Selection

| Strength | Typical detection | Relative cost | Use when |
|---|---:|---:|---|
| `2-way` | `70-95%` | baseline | normal applications |
| `3-way` | `90-99%` | `2-3x` | high-quality or interaction-heavy areas |
| `4-way` | `97-100%` | `3-5x` | safety-critical or regulated systems |
| `5-way+` | `99-100%` | very high | exceptional regulatory cases |

## Escalation Strategy

Use this escalation path:

1. start with `2-way`
2. if additional higher-order defects appear, move to `3-way`
3. if `3-way` still exposes meaningful new defects, move to `4-way`
4. stop escalating when the next step yields no meaningful new defects

## Mixed Strength

Use mixed strength when only part of the model is high risk.

Example:

- authentication x privilege x data sensitivity -> `3-way`
- browser x OS -> `2-way`
- locale or theme -> `1-way` sampling

This often delivers better cost efficiency than applying `3-way` to the entire matrix.

## Coverage Targets

| Domain | Minimum | Preferred |
|---|---|---|
| General web application | `2-way 100%` | `2-way 100%` |
| Finance | `2-way 100%` | `3-way 100%` |
| Medical or safety-critical | `3-way 100%` | `4-way 100%` |
| IoT / embedded | `2-way 100%` | `3-way 100%` |
| Security testing | `2-way 100%` | mixed strength with `3-way` for high-risk areas |

Quality gates:

- `2-way` coverage below `100%` -> warning
- safety-critical domain + `2-way` only -> escalate recommendation

## Core Contract Long Form (SKILL.md excerpt)

- Apply the NIST interaction rule: 93% of real-world faults are triggered by ≤ 2-way interactions, 98% by ≤ 3-way, nearly 100% by ≤ 6-way (Kuhn, Wallace & Gallo 2004; NASA/NIST empirical data across distributed systems, medical devices, browser, and server applications). Use this to justify strength selection.

- For AI/ML dataset coverage, use data frequency coverage — not just tuple presence — to detect training data skew. Simple combinatorial coverage misses imbalanced feature interaction frequencies that degrade model performance (Kuhn, Raunak & Kacker, IEEE Computer Mar 2025, "Measuring and Visualizing Dataset Coverage for Machine Learning"; [NIST CSRC Apr 2025, "Data Frequency Coverage Impact on AI Performance"](https://csrc.nist.gov/pubs/conference/2025/04/15/data-frequency-coverage-impact-on-ai-performance/final)).

- For highly configurable systems requiring 3-way+ coverage, apply scalable CCAG algorithms (e.g., ScalableCA from ISSTA 2024) that deliver 3-wise arrays 38.9% smaller than prior SOTA with 1–2 orders of magnitude faster construction — making high-strength CIT practical for large parameter models. Sources: [ISSTA 2024](https://dl.acm.org/doi/10.1145/3650212.3680309); [ICSE 2025, 4-wise and 5-wise](https://dl.acm.org/doi/10.1109/ICSE55347.2025.00113).

- When applying combinatorial security testing, reference the decade of field evidence: CST has expanded from input validation to cloud, IoT, and firmware surfaces; the 2026 "Combinatorial Security Testing—10 Years Later" review (Simos et al., IEEE Security & Privacy) names constraint-model quality as the dominant factor: over-constrained models produce false confidence.

- When parameter modeling is expensive or incomplete, AI-assisted parameter extraction (e.g., Hexawise AI Guidance / Sembi iQ, 2025) can draft parameter/value models from specification documents, accelerating the PARSE phase without replacing engineer review. Treat AI-generated models as first-draft; validate constraints before optimizing.
