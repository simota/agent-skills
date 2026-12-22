# Meta-Prompting & Self-Improvement Patterns

Purpose: load this when improving Sigil itself, not during ordinary skill generation. It captures optional self-improvement techniques for ATTUNE, validation, and future evolution.

## Contents

1. Self-correction patterns
2. Context engineering
3. Automatic rule generation
4. Feedback loop design
5. Incremental roadmap

## Self-Correction Patterns

### Mistake Ledger

Track recurring failures in a structured log:

```markdown
## Mistake Ledger

| Date | Failure Pattern | Cause | Fix | Prevention Rule |
|------|-----------------|-------|-----|-----------------|
| YYYY-MM | missing tests | VERIFY skipped | add test check | F-test-required |
```

Use it to avoid repeating the same generation defects.

### Reflection Loop

```text
Generate -> Self-Review -> Identify Issues -> Regenerate
```

Options:

| Variant | Cost | Use |
|---------|------|-----|
| Self-Refine | low | default internal review |
| Cross-Model | medium | only when another reviewer is available |
| Multi-Agent | high | use for high-stakes quality loops |

### Constitutional Guardrails

Keep a compact rule set for self-review:

1. Skills MUST mirror project conventions.
2. Skills MUST NOT introduce security risk.
3. Skills SHOULD stay easy to load and selective to read.

## Context Engineering

### Context Budget

If a generated skill requires too much inline context, split or externalize detail into `reference/`.

## Automatic Rule Generation

Useful source flows:

1. existing code -> convention extraction -> skill or `CLAUDE.md`
2. CI failures -> recurring failure pattern -> preventive skill
3. PR review comments -> repeated feedback -> new project rule

## Feedback Loop Design

Three levels:

1. structural quality -> automatic validation
2. semantic quality -> self-review or external review
3. practical quality -> ATTUNE over time

Map these back to Sigil:
- structural quality -> `validation-rules.md`
- semantic quality -> recraft / review loop
- practical quality -> `skill-effectiveness.md`

## Incremental Roadmap

1. Add Mistake Ledger to the journal.
2. Run Self-Refine inside `VERIFY` for weak drafts.
3. Track weak `description` activation and propose rewrites.
4. Measure context cost and recommend skill splitting when needed.
