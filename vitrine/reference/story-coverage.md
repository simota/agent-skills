# Story Coverage

Purpose: `coverage` Recipe contract — metrics, targets, CI gate and gap report for how well stories represent the component library.

## Scope Boundary

- IN scope: story-coverage metrics, CI gates, gap reporting, naming conventions, state vs prop coverage, viewport coverage.
- OUT of scope: code coverage (`radar`), generic Storybook patterns (`story` / `catalog`), visual regression methodology (`vrt`), Chromatic-specific (`chromatic`).

**Two different numbers.** `@storybook/addon-vitest` with `vitest --project=storybook --coverage` measures *code* executed by the stories, and only for files the stories load. It does not report components that have no story. L1-L5 below come from an inventory of component files against story files; report both numbers under their own names.

## Coverage Levels and Targets

| Level | Definition | MVP | Growth | Mature | Design system |
|-------|-----------|-----|--------|--------|---------------|
| L1 — File | % components that have a `.stories.*` file | 60% | 80% | 95% | 100% |
| L2 — State | % component states represented (default, disabled, loading, error) | 30% | 60% | 80% | 95% |
| L3 — Prop permutation | % distinct relevant prop combos with stories | 10% | 30% | 50% | 80% |
| L4 — Viewport | % layout-sensitive stories run at multiple viewports | 0% | 30% | 70% | 90% |
| L5 — Theme | % stories run at light + dark | 0% | 50% | 90% | 100% |

Overly aggressive targets early create story noise. `SKILL.md`'s `>=80%` variants × states × interactions target applies to the mature stage.

## Inventory

```sh
# Components without stories
comm -23 \
  <(find src/components -name '*.tsx' ! -name '*.stories.*' ! -name '*.test.*' | sed 's/\.tsx$//' | sort) \
  <(find src/components -name '*.stories.*' | sed 's/\.stories\..*//' | sort)
```

## State Coverage Definition

| Component | Required states |
|-----------|----------------|
| Button | default, hover, active, focus, disabled, loading |
| Input | empty, filled, focus, error, disabled, readonly |
| Modal | open, closing, with-content, scrollable |
| Card | default, with-image, with-actions, loading, empty |
| List | empty, single-item, many-items, loading, error |
| Form | pristine, dirty, validating, submitted, error |

State coverage requires an explicit story per state, not args toggling alone.

## Prop-Permutation Strategy

| Approach | When |
|----------|------|
| Pairwise (PICT) | Combinatorially large components; axis minimization → `Matrix` |
| State machine | Only some combinations are legal |
| Equivalence classes | Props with interchangeable values |
| Args matrix story | One story rendering all combinations for visual review |

For size (3) × variant (4) × color (3) = 36 combinations: pairwise 12 stories, equivalence classes 4, matrix 1.

## CI Gates

| Gate | Behavior |
|------|----------|
| Block PR if L1 drops below threshold | New components must have stories |
| Warn-only on L1 drop | Soft enforcement |
| Time-decay | Tolerate gaps for 30 days, then block |

Set the threshold at the current baseline and ratchet; a 100% gate from day 1 blocks every PR and gets disabled.

## Quality over Count

A story counts only when it has meaningful args, realistic data (no `lorem ipsum`), and a `play` function where the component is interactive. Edge cases (long text, empty arrays, errors) are represented. Remove trivial stories in the quarterly review.

Naming: `Default`; `Disabled` / `Loading` / `Error`; `WithIcon`; `Mobile` / `Tablet` / `Desktop`; `Dark` / `HighContrast`; `LongText` / `EmptyList`.

## Gap Report

```
Story Coverage Report
=====================
L1 (file):  <pct> (<with>/<total>)
L2 (state): <pct>   L3 (prop): <pct>   L4 (viewport): <pct>   L5 (theme): <pct>
Code coverage from stories: <pct>

Missing stories (<n> components): <path> — <owner>
Missing critical states: <component> (<state>)
Trend (last 30 days): L1 <from> → <to>, L2 <from> → <to>
```

## Output Template

```yaml
story_coverage:
  project_stage: mvp | growth | mature | design_system
  components_total: <n>
  stories_total: <n>
  metrics: {l1: <pct>, l2: <pct>, l3: <pct>, l4: <pct>, l5: <pct>, code_from_stories: <pct>}
  targets: {l1: <pct>, l2: <pct>, l3: <pct>, l4: <pct>, l5: <pct>}
  ci_gate: {strategy: block | warn | time_decay, threshold_l1: <pct>}
  gap_report: {missing_components: <n>, critical_state_gaps: []}
  story_quality_audit: {last_run: <date>, trivial_stories_to_remove: <n>, stories_to_deepen: <n>}
  trend_30d: {l1: <from_to>, l2: <from_to>}
```
