# SCAMPER Creativity Technique Reference

Purpose: Flux's single-pass SCAMPER contract for transforming an existing artifact. The seven lenses are model-known; use them when the goal is incremental transformation rather than first-principles reinvention.

## Scope Boundary

- **flux `scamper`**: lens-by-lens transformation of an existing artifact. Produces a 7-cell idea matrix with prompt-bank-driven ideation per lens.
- **flux `reframe` (default)**: full DEEP pipeline — assumptions, cross-domain combine, perspective shift, crystallize. Use when the *frame*, not the artifact, is stuck.
- **flux `cross`**: cross-domain Bisociation only. SCAMPER is intra-artifact modification; `cross` is inter-domain knowledge transfer.
- **flux `challenge`**: First Principles and Assumption Reversal. Use when the question is "should this exist at all?" not "how do we modify it?".
- **flux `analogy`**: structural mapping from a source domain. SCAMPER lens A (Adapt) is analogy-adjacent but shallower — `analogy` goes deeper into structural alignment.
- **flux (elsewhere)**: iterative dialogue brainstorming. SCAMPER is a single-pass checklist; Flux is multi-turn co-creation.
- **spark (elsewhere)**: feature proposal from data. SCAMPER feeds Spark with raw idea candidates.

## Workflow

```
ENTER    →  receive target artifact (product, process, feature, service)
         →  verify it is concrete enough for lens-by-lens probing

PROBE    →  apply each of 7 lenses with its prompt bank
         →  generate ≥3 ideas per lens (minimum 21 raw ideas)

FILTER   →  ASN test per idea (Actionability / Specificity / Novelty)
         →  drop synonym-substitutions and trivially-true modifications

MATRIX   →  arrange surviving ideas into 7-lens × N-ideas grid
         →  flag lens-pair tensions (e.g., Eliminate vs Combine)

DELIVER  →  hand to Spark (feature proposals) or Magi (decision among
            modified variants) with lens citations
```

## Lens Selection Heuristics

| Symptom | Strongest lenses |
|---------|------------------|
| "It's too complicated" | E (Eliminate), M (minify) |
| "It's too generic" | S (Substitute), P (other use) |
| "It's too slow" | M (modify timing), E (eliminate steps), R (reverse order) |
| "Users don't understand it" | A (adapt familiar metaphor), S (substitute language) |
| "Competitors copy us" | C (combine unique pairs), R (reverse industry default) |
| "We've optimized everything" | R (reverse), P (other use) |

## Rules

- Never run SCAMPER as the entire reframing; pair with `challenge` or `shift` upstream.
- Narrow a vague target ("our company") to a concrete artifact first.
- Combine means fusion (shared mechanism, user, or moment), not concatenation. Substitute the function, not the label.
- Do not skip Reverse: it is the highest-novelty lens.
- For Eliminate, state what depends on the removed part.
- Report the top 5-7 cross-lens candidates, not all 21+ raw ideas.

## Handoff

- **To Spark**: surviving ideas with lens citations as feature proposal candidates.
- **To Magi**: when 3+ modified variants compete and a decision is needed.
- **To Flux**: when one cell looks promising but underdeveloped — open iterative dialogue on that cell.
- **To Omen**: Eliminate and Reverse cells that may carry hidden failure modes — pre-mortem before committing.
- **To `analogy`**: Adapt-lens hits that deserve deeper structural mapping, not just surface borrowing.
