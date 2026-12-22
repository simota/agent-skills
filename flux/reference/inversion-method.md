# Inversion Method Reference

Purpose: Flux's inversion contract — negate the goal, enumerate what would guarantee failure, and derive an avoid-list. Use when forward analysis is saturated, survivorship bias clouds the picture, or goal-positive framing masks obvious failure modes.

## Scope Boundary

- **flux `inversion`**: invert the goal, enumerate failure-guarantees, derive avoid-list. Produces failure-mode list with avoidance actions, not full RPN scoring.
- **flux `reframe` (default)**: full DEEP pipeline. Inversion is one tool in CHALLENGE; this subcommand isolates it.
- **flux `challenge`**: First Principles and Assumption Reversal. Reversal flips assumptions; inversion flips the *goal*.
- **flux `shift`**: perspective rotation across stakeholders/timeframes. Shift rotates viewpoint; inversion negates the objective.
- **flux `analogy`**: source-domain mapping. Analogy borrows shape; inversion subtracts.
- **omen (elsewhere)**: pre-mortem with RPN/AP scoring of failure modes. Inversion *generates* failure scenarios; Omen *quantifies and ranks* them. Inversion is upstream — feed Omen.
- **flux (Subtract mode, elsewhere)**: iterative subtraction dialogue. Inversion is a single-pass goal-flip; Flux Subtract is multi-turn pruning.
- **void (elsewhere)**: YAGNI scope cutting. Void removes work-not-yet-done; inversion surfaces failure-paths to avoid.

## Workflow

```
ENTER    →  state the goal in positive form
         →  capture context, constraints, desired outcome

INVERT   →  rewrite the goal as its negation
         →  "succeed at X" → "guarantee failure at X"

ENUMERATE →  list ≥10 ways to guarantee that failure
          →  use prompt bank: behaviors, structures, decisions, omissions

CLUSTER  →  group failure-paths by mechanism (technical, social,
            economic, cognitive, temporal)

AVOID    →  derive avoid-list — concrete actions / non-actions
         →  each failure-path → at least one avoidance commitment

VIA NEG  →  apply Taleb subtraction — what to *stop doing* often
            outranks what to start doing

DELIVER  →  hand to Omen (RPN/AP scoring), Magi (decision), or
            user (avoidance commitments)
```

## Failure-Mode Categories (enumeration scaffold)

| Category | Example failure-paths |
|----------|-----------------------|
| Technical | Single point of failure, untested critical path, dependency on deprecated API |
| Social | Key person dependency, unaligned incentives, decision-by-consensus on irreversible calls |
| Economic | Negative unit economics masked by growth, cost surprise at scale, vendor lock-in |
| Cognitive | Confirmation bias in metrics, sunk cost commitment, planning fallacy on timeline |
| Temporal | Race condition between teams, market window miss, regulatory deadline misread |
| Structural | Misaligned org-to-system boundary, ownership ambiguity, escalation path missing |

Aim for coverage across categories — single-category failure lists betray a blind spot.

## Rules

- Actually rewrite the goal as its negation; invert specific decisions, milestones, or assumptions, not "the whole project".
- Push to ≥10 failure-paths and cover all 6 categories; include paths from others' postmortems, not only ones the team already discusses.
- Every avoid-list item has an owner or a trigger.
- Via negativa identifies fragile additions to stop; it does not remove everything.
- Do not skip the Omen handoff: inversion generates failure scenarios, Omen quantifies them.

## Handoff

- **To Omen**: failure-path list as candidates for RPN/AP scoring and pre-mortem ranking. Inversion is the *generation* engine; Omen is the *prioritization* engine.
- **To Magi**: when avoidance commitments conflict with proposed actions — decision needed.
- **To Flux (Subtract mode)**: via negativa candidates — iterate on what to stop doing.
- **To Spark**: failure-paths sometimes invert into feature ideas (the avoidance becomes the differentiator).
- **To Void**: avoidance commitments that imply scope cuts.
- **To `analogy`**: failure-paths that resemble known patterns from other domains — borrow their countermeasures.
- **To User**: final avoidance commitments with owners and triggers, alongside the original forward plan.
