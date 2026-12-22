# Test Oracle Design Reference

Purpose: Choose the test oracle per acceptance criterion when expected output is unknown, too expensive, or non-deterministic, and emit the oracle plan Builder and Radar implement.

## Scope Boundary

- **attest `oracle`**: Test oracle pattern selection (this document).
- **attest `verify` (elsewhere)**: Compliance verdict from spec.
- **attest `property` (elsewhere)**: Property generators with their own oracles.
- **Builder (elsewhere)**: Implementing the oracle.
- **Radar (elsewhere)**: Authoring example tests against the oracle.
- **Oracle (the agent, distinct from this concept)**: AI/ML evaluation; unrelated to test oracles.

## Oracle Patterns

| Pattern | Use when | Strength | Risk |
|---------|----------|----------|------|
| **Specification** | Spec gives explicit expected output | Authoritative | Spec ambiguity → wrong oracle |
| **Reference impl** | A simpler/slower correct version exists | High confidence | Reference may have bugs too |
| **Differential** | Two impls of same spec | Mutual checking | Both may share a flaw |
| **Metamorphic** | Expected output unknown but relations hold | Tests untestable code | Relations need design care |
| **Golden master** | Legacy / migration | Pinning current behavior | Pins bugs as "correct" |
| **Statistical** | Non-deterministic (ML, randomized) | Distribution-aware | Flaky on tight thresholds |
| **Consistency** | Cross-state invariant | Catches drift | Doesn't catch "wrong but consistent" |
| **Human review** | Subjective (UX, NL gen) | Final arbiter | Slow, costly, biased |

## Pattern Rules

- **Reference implementation**: the reference is slower, simpler, and obviously correct — not a renamed copy of the optimized one.
- **Differential**: at least one implementation is independently derived; two that share a library share its bugs.
- **Metamorphic**: derive relations (permutation, scaling, symmetry, composition, subset, translation invariance) from the spec or domain truth, never from the implementation.
- **Golden master**: capture the baseline before the refactor, normalize timestamps, IDs, and whitespace first, and never regenerate instead of investigating a diff. Regeneration needs human approval; CI rejects auto-regeneration.
- **Statistical**: use Chi-square, KS test, or confidence intervals, not point comparison; calibrate thresholds on history so they catch regression but not noise.
- **Consistency**: the same invariant also alarms in production.
- **Model-based**: run random command sequences against the real system and a simple model (Hypothesis `RuleBasedStateMachine`, fast-check commands).
- **Human review**: requires a rubric and measured reviewer agreement; a cheaper proxy gates CI but does not replace sampled human review.
- Validate every oracle suite with mutation testing.

## AC → Oracle Selection

| AC characteristic | Oracle |
|-------------------|--------|
| "Output equals X" with concrete value | Specification |
| "Output equals reference impl" | Reference |
| "Two implementations agree" | Differential |
| "Output unknown but relation R holds" | Metamorphic |
| "Refactor preserves behavior" | Golden master |
| "Statistical accuracy ≥ N%" | Statistical |
| "State invariant I holds" | Consistency or Model-based |
| "Subjective quality" | Human + cheaper proxy |

## Choosing Multiple Oracles

A robust suite layers oracles:

```
Spec (explicit examples) — fast feedback
+ Property (forall) with metamorphic relations — exploration
+ Differential against reference — confidence
+ Golden for complex outputs — pinning
+ Statistical for stochastic — distribution check
+ Consistency for cross-system invariants — drift detection
```

## Workflow

```
EXTRACT     →  per AC, identify what makes "correct" determinable
            →  classify into the patterns above

DESIGN      →  primary oracle: best-fit pattern
            →  secondary: cheaper proxy for fast feedback

DERIVE MRs  →  for metamorphic: enumerate relations from spec invariants
            →  document each MR with rationale

GOLDEN      →  freeze only behavior verified correct (not just current output)
            →  normalization rules (timestamps, IDs)
            →  regen policy: human review required

STATISTICAL →  baseline measurement; thresholds with margin
            →  flake budget; rerun rule

CONSISTENCY →  cross-system invariants; alarm on drift
            →  pair with monitoring

HUMAN       →  sample size; reviewer instructions; rotation
            →  cheaper automated proxy for CI gating

CI          →  fast oracles: PR; slow + statistical: nightly
            →  golden updates require code review

HANDOFF     →  Builder: implement oracle code
            →  Radar: example tests against the oracle
            →  Siege mutation: validate oracle catches mutants
```

## Output Template

```markdown
## Test Oracle Plan: [Module / AC set]

### Per-AC Oracle Mapping
| AC | Pattern | Justification | Cost |
|----|---------|---------------|------|
| AC-001 | Specification | Spec lists 3 concrete examples | Low |
| AC-002 | Metamorphic | Expected output unknown; symmetry MR holds | Med |
| AC-003 | Differential | Reference impl in legacy code | Med |
| AC-004 | Golden master | Pre-migration HTML render baseline | Med (review) |
| AC-005 | Statistical | Stochastic ML model; accuracy threshold | High |
| AC-006 | Consistency | Cache ↔ DB invariant | Low |

### Metamorphic Relations
- MR1: permutation invariance — sort(perm(L)) == sort(L)
- MR2: scaling — sum(L*2) == 2*sum(L)
- MR3: subset refinement — search(q + extra) ⊆ search(q)

### Golden Files
- Path: tests/golden/
- Normalization: strip timestamps, UUIDs
- Update policy: human review + label approved-by

### Statistical Thresholds
- Accuracy ≥ 0.85 (95% CI lower bound)
- Distribution chi-square p > 0.01

### Consistency Invariants
- Cache value == DB value (eventual; max 5s lag)
- Audit count == metric count (per hour bucket)

### Human Review Plan
- Sample: 50 random outputs / week
- Reviewers: 2-of-3 majority
- Rubric: clarity (1-5), accuracy (1-5)
- Cheaper proxy: length 50-200 words, profanity filter

### Mutation Testing
- Run Siege mutation against oracle suite
- Mutants killed: target ≥ 70%

### Handoffs
- Builder: implement reference impl + golden update tooling
- Radar: example tests against each oracle
- Siege: mutation campaign to validate oracles
```

## Deliverable Contract

When `oracle` completes, emit:

- **Per-AC oracle mapping** with justification.
- **Metamorphic relations** documented with rationale.
- **Golden file** management plan + normalization.
- **Statistical thresholds** with calibration data.
- **Consistency invariants** + cross-system pairing.
- **Human review** plan with rubric and cheaper proxy.
- **Mutation testing** validation plan.
- **Handoffs**: Builder, Radar, Siege.
