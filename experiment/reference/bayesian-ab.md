# Bayesian A/B Testing Reference

Purpose: Design Bayesian A/B tests — specify priors, update with data to form posteriors, report credible intervals and probability-to-beat, and make decisions via ROPE (Region of Practical Equivalence) or expected loss. Bayesian A/B complements frequentist testing; it is the preferred framing when decision-makers think in probabilities rather than p-values.

## Scope Boundary

- **experiment `bayesian`**: Bayesian A/B design & analysis (this document).
- **experiment `ab` (elsewhere)**: Frequentist fixed-sample design.
- **experiment `sequential` (elsewhere)**: Anytime-valid frequentist.
- **experiment `analyze` (elsewhere)**: General result analysis.
- **Magi (elsewhere)**: Decision arbitration under uncertainty.
- **oracle (elsewhere)**: ML-adjacent Bayesian inference outside experiments.

## Model Choice

| Metric | Likelihood | Prior |
|--------|-----------|-------|
| Conversion | Bernoulli | Beta (table below) |
| Continuous, light tail | Normal | Normal-Inverse-Gamma |
| Revenue, AOV, heavy tail | log-Normal, negative binomial, or Bayesian bootstrap | Weakly informative on the log scale |

Revenue is not Normal; a Normal likelihood on raw revenue is a design defect.

## Decision Rules

Bayesian lets you pick a decision rule that matches business cost.

### Rule 1 — Probability to beat

Ship if P(θ_T > θ_C) > 0.95 (or 0.80, depending on risk appetite).

Simple, but can ship tiny "wins".

### Rule 2 — ROPE (Region of Practical Equivalence)

Define a ROPE around 0 (e.g., ±1% relative lift). Decision:
- If 95% credible interval on uplift is entirely above ROPE → ship.
- If entirely below → kill.
- If overlaps ROPE → inconclusive.

Forces you to state what's practically meaningful.

### Rule 3 — Expected loss

Compute expected loss for each action:
- L(ship) = E[max(θ_C - θ_T, 0)] — cost if treatment is actually worse.
- L(keep) = E[max(θ_T - θ_C, 0)] — cost of not shipping an improvement.

Ship when L(ship) < threshold (cost-aligned, e.g., $0.01/user).

### Rule 4 — Value of Information

Cost-benefit of running longer vs deciding now. Classical Bayesian decision theory.

## Peeking Under Bayesian

Bayesian posteriors update freely with data, so peeking doesn't invalidate inference. But it invalidates **fixed decision thresholds** ("ship when P > 0.95") — you might cross 0.95 by chance if you check continuously.

Solutions:
- Use expected-loss stopping (ROPE) rather than probability-to-beat.
- Combine with sequential / always-valid frequentist bounds (confidence sequences).
- Accept the philosophy: peek, but decide via expected loss, not threshold-crossing.

## Prior Specification

Core challenge — priors matter, especially with small samples.

| Situation | Recommended prior |
|-----------|-------------------|
| No historical data | Weakly informative (Beta(1,1) or Beta(2,2)) |
| Strong historical baseline | Informed prior anchored to historical rate with effective sample size ≤ 10% of experiment n |
| Prior belief | Document explicit prior; sensitivity-analyze |
| Multi-tenant / multi-segment | Hierarchical model with partial pooling |

**Sensitivity analysis is mandatory**: re-run with weakly informative + informed priors; verify conclusion doesn't change.

## Hierarchical Models

For multi-segment experiments (per-country, per-plan), fit a hierarchical model where segment-specific effects share a common hyper-prior. Benefits:

- Partial pooling — segments with small n borrow strength from others.
- Shrinkage reduces false "winning" segments.
- Natural for heterogeneous treatment effects.

Use PyMC, Stan, or Turing.jl.

## Output Template

```markdown
## Bayesian A/B Analysis: [Experiment]

### Model
- **Metric**: [conversion / revenue / ...]
- **Likelihood**: [Bernoulli / Normal / log-Normal / NB]
- **Prior**: [Beta(a, b) / Normal / hierarchical]
- **Rationale**: [historical rate / weakly informative / anchored]

### Data
| Variant | n | successes / mean | variance |
|---------|---|------------------|----------|
| Control | [...] | [...] | [...] |
| Treatment | [...] | [...] | [...] |

### SRM
- [ ] SRM passed (p ≥ 0.001)

### Posterior
| Variant | Posterior mean | 95% credible interval |
|---------|----------------|----------------------|
| Control | [...] | [...] |
| Treatment | [...] | [...] |
| Uplift (T − C) | [...] | [...] |

### Probabilities
- P(T > C) = [...]
- P(uplift > X%) = [...]
- P(in ROPE) = [...]

### Expected Loss
- L(ship) = [...]
- L(keep) = [...]
- Loss threshold: [...]

### Decision Rule Applied
- [ROPE / expected-loss / probability threshold]
- **Verdict**: SHIP / KEEP / MORE DATA

### Sensitivity Analysis
- Re-run with weakly informative prior: [same verdict / differs]
- Re-run with informed prior: [same / differs]

### Handoffs
- Launch: if SHIP
- Magi: if ambiguous
- Pulse: update historical priors
- Experiment Lead: post-mortem
```

## Anti-Patterns

| Anti-pattern | Fix |
|--------------|-----|
| No prior documentation | Document explicit prior; sensitivity-analyze |
| Too-strong prior dominates small-n test | Cap effective prior sample size ≤ 10% of data |
| Using "P > 0.95" with continuous peeking | Use ROPE or expected-loss stopping |
| Ignoring SRM because "Bayesian doesn't need it" | SRM still invalidates comparability; always check |
| Not sensitivity-analyzing prior | Prior that changes the verdict is a problem |
| Confusing credible interval with CI | They mean different things; use Bayesian language |
| Ignoring ROPE | "P > 0.95 for any tiny uplift" ships trivial changes |
| Bayesian with bad likelihood choice | Revenue is not Normal; use log-Normal or NB |
| Shipping without expected-loss analysis | Cost-aware decision-making is the point of Bayesian |

## Deliverable Contract

When `bayesian` completes, emit:

- **Model** (metric, likelihood, prior with rationale).
- **Posterior** (means + credible intervals per variant and uplift).
- **Probability statements** (P(T > C), P(uplift > X%), P(in ROPE)).
- **Expected loss** computation.
- **Decision rule + verdict** (ROPE or expected-loss based).
- **Sensitivity analysis** across priors.
- **SRM check** (always).
- **Handoffs**: Launch, Magi, Pulse.

## Sources

- Kruschke & Liddell, "Bayesian New Statistics" (2018) — ROPE + credible intervals
- Spotify Engineering, *Risk-Aware Product Decisions in A/B Tests with Multiple Metrics* (2024) — expected-loss rules across a metric portfolio
