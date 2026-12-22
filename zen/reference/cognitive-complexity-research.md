# Cognitive Complexity Thresholds

Purpose: Use this file when readability problems are driven by control flow, nesting, or test-specific complexity. Metric definitions are model-known.

## Operational Thresholds

### Primary metrics

| Metric | Thresholds | Tool examples |
|--------|------------|---------------|
| **Cognitive Complexity** | `0-5 low`, `6-10 medium`, `11-15 high`, `16+ critical` | SonarQube, ESLint |
| **Cyclomatic Complexity** | `1-10 low`, `11-20 medium`, `21-50 high`, `50+ critical` | SonarQube, ESLint, PMD |
| **Maintainability Index** | `0-9 high risk`, `10-19 medium`, `20-100 healthy` | VS Code analysis |
| **Nesting Depth** | `1-2 low`, `3 medium`, `4 high`, `5+ critical` | ESLint `max-depth` |

Default ESLint limits when the repository has none: `complexity` 15, `max-depth` 4, `max-lines-per-function` 50, `max-params` 5. ESLint core `complexity` is cyclomatic; cognitive complexity needs `eslint-plugin-sonarjs`.

### Supporting metrics

| Metric | Target |
|--------|--------|
| Code churn rate | `<=3` quick rewrites per area |
| PR size | `200-400 LOC` |
| Change failure rate | `<15%` |
| Review time | `<24-48 hours` |

## Test-Aware Complexity (CCTR)

- Standard cognitive-complexity tools often under-score generated or annotation-heavy tests.
- CCTR adds test-specific signals such as assertion density, test-structure patterns, and semantic roles.
- Use CCTR as a secondary aid when refactoring tests; keep `test-refactoring.md` as the primary operational guide.

## Zen Workflow

1. Measure `Before` with the same toolset you will use for `After`.
2. Identify the main driver, not just the loudest symptom. Essential domain complexity is clarified, not abstracted away.
3. Pick one recipe at a time.
4. Apply the change inside the active scope tier.
5. Re-measure and verify that the improvement is real.

Preferred target for focused cleanup: reduce cyclomatic complexity by `15-25%` without changing behavior.

**Source:** [ScienceDirect: Cognitive Complexity as Predictor](https://www.sciencedirect.com/science/article/abs/pii/S0164121222002370) · [Arxiv: Rethinking Cognitive Complexity for Unit Tests (CCTR)](https://www.arxiv.org/abs/2506.06764)
