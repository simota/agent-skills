# Chaos Engineering & Observability Integration

Purpose: Use this file when chaos work needs observability design, CI maturity guidance, Game Day practice rules, or anti-pattern checks.

Metrics define the steady state, logs explain failure context, and traces reveal propagation paths. Capture all three before injecting; an experiment without them is `CA-01`.

## CI/CD Integration Maturity

| Level | Integration style | Automation | Environment |
| --- | --- | --- | --- |
| `L1` | manual Game Day | none | staging |
| `L2` | pre-release gate | partial | staging |
| `L3` | PR or merge pipeline | automated | test environment |
| `L4` | continuous chaos | fully automated | canary + production |
| `L5` | adaptive chaos | autonomous | multiple environments |

An `L3` gate runs: deploy to test → wait for healthy → capture baseline (5 min) → inject one fault → verify recovery against the baseline within 10% tolerance.

## Game Day Practice Rules

| Rule | Why it matters |
| --- | --- |
| Blameless culture | findings should improve systems, not punish individuals |
| Work in daylight hours | Game Day is for learning, not firefighting at `2AM` |
| Prepare `3-6 months` ahead for mature programs | SLOs, runbooks, and stakeholder alignment take time |
| Escalate gradually | single service -> multi-service -> zone failure |
| Include non-engineering stakeholders | product and business impact matters during failure drills |
| Repeat regularly | monthly or quarterly practice builds muscle memory |
| Record a timeline | postmortems and action tracking need exact sequence data |

### Common Game Day Failures

| Failure | Result | Prevention |
| --- | --- | --- |
| kill switch not tested | injection cannot be stopped | test the kill switch in advance |
| stakeholders not notified | chaos is mistaken for an incident | announce scope beforehand |
| recovery unclear | time lost after the experiment | document rollback steps per scenario |
| insufficient metrics | impact cannot be measured | validate observability before the drill |
| scope too large | accidental cascading incident | start with the smallest blast radius |

## Chaos Anti-Patterns

| ID | Anti-pattern | Fix |
| --- | --- | --- |
| `CA-01` | Blindfolded Chaos | build metrics, logs, and traces first |
| `CA-02` | Big Bang Experiment | expand from staging or canary to production gradually |
| `CA-03` | Chaos without Hypothesis | require a steady-state hypothesis before injection |
| `CA-04` | One-Off Game Day | run recurring Game Days and automate proven scenarios |
| `CA-05` | Findings Without Actions | assign owners and severities to every gap |
| `CA-06` | Copy-Paste Experiments | design faults around your own dependency graph |
| `CA-07` | Chaos as Blame Tool | keep the process blameless and system-focused |
