# Analogical Thinking & Structural Mapping Reference

Purpose: Flux's structural-mapping contract — align *relations* (not surface features) from a source domain to the target problem, then test where the analogy breaks.

## Scope Boundary

- **flux `analogy`**: structural mapping from a source domain into the target problem. Produces aligned-relations table with novelty, transferability, and breakdown points.
- **flux `reframe` (default)**: full DEEP pipeline — analogy is one optional stage inside COMBINE.
- **flux `cross`**: Bisociation-style cross-domain combine. Cross treats two domains as raw material to fuse; `analogy` aligns *relations* and tests transfer.
- **flux `scamper`**: intra-artifact modification. Lens A (Adapt) is shallow analogy; `analogy` is the deep version.
- **flux `challenge`**: assumption reversal. Use first if the source domain itself encodes hidden assumptions.
- **flux `inversion`**: invert-the-goal. Inversion asks "what guarantees failure"; analogy asks "what shape solved it elsewhere".
- **flux (elsewhere)**: iterative dialogue. Analogy is a single mapping pass; Flux can develop one analogy across turns.
- **field (elsewhere)**: empirical validation. Analogies predict; research confirms transferability.

## Workflow

```
ENTER    →  state target problem as a relational structure
         →  list entities, relations, constraints, flows, goals

DISTANCE →  decide near vs far analogy budget
         →  near = same industry; mid = adjacent; far = distant domain / nature

HUNT     →  search candidate sources (catalog + free-form)
         →  generate ≥5 candidates across the chosen distance

MAP      →  align relations source → target (not objects → objects)
         →  mark which relations transfer cleanly, which break

TEST     →  identify breakdown points — where the analogy lies
         →  rate transferability (high / partial / metaphor-only)

DELIVER  →  hand to Spark (feature ideas), Atlas (architecture
            patterns), Magi (cross-option decision)
```

## Near vs Far Analogy

| Distance | Source | Strength | Risk |
|----------|--------|----------|------|
| **Near** | Same industry, similar product | High transferability, low novelty | Reinforces industry orthodoxy |
| **Mid** | Adjacent industry, different scale | Balanced novelty/transferability | Surface-similar traps |
| **Far** | Distant domain (biology, physics, history, art) | High novelty, hard to transfer | Metaphor masquerading as insight |

Innovation research (Gentner; cross-industry studies of financial-services lateral thinking) shows far analogies yield the most viable novelty when relational alignment is rigorous — and the most empty rhetoric when it is not.

## Rules

- Align the relational system, not the entities; surface similarity alone is decoration.
- Generate ≥5 candidates and kill 4; do not lock onto the first.
- Check which source constraint is absent in the target (often invalidates transfer) and which target constraint is absent in the source.
- Name the breakdown point of every surviving analogy.
- Deliberately seek analogies that contradict the preferred reframing.
- Analogy output is a hypothesis, never evidence; validate before betting.
- Do not skip near analogies: they often transfer cleanest.

## Handoff

- **To Spark**: high-transferability mappings as feature concept candidates.
- **To Atlas**: structural patterns that map to architecture decisions (hub-and-spoke, succession, mycorrhiza).
- **To Magi**: when multiple analogies suggest competing actions — decision needed.
- **To Flux**: when one analogy looks promising but the mapping is incomplete — iterate.
- **To Omen**: breakdown points as failure-mode candidates for pre-mortem.
- **To `inversion`**: when the analogy suggests a path, run inversion on that path to surface failure modes.
- **To Field**: high-novelty far analogies needing empirical validation before commitment.
