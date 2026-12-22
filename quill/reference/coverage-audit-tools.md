# Coverage Audit Tools

Purpose: Read this when Quill must measure JSDoc coverage, type coverage, link health, example coverage, or produce documentation audit reports.

## Coverage Metrics Targets

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Public API JSDoc | 100% | Functions/classes without JSDoc |
| Type Coverage | 95%+ | `any` types remaining |
| README Sections | 100% | Essential sections present |
| Link Health | 100% | No broken links |
| Example Coverage | 80%+ | Public APIs with @example |

## Measurement Rules

- **JSDoc coverage** = exported functions, classes, and interfaces with a JSDoc block ÷ all exported ones. Measure with `ts-morph`, TypeDoc validation, or the project's existing tool, and list file, line, name, and kind for each gap.
- **Type coverage**: `npx type-coverage --detail --strict --at-least 95`. A `grep` count of `any` is a triage aid, not the metric.
- **Links**: `markdown-link-check --config .markdown-link-check.json <file>`. Pass the config explicitly; ignore localhost and internal hosts, set a timeout, and retry on 429.
- Record the before and after values with the same tool and the same scope.

## CI Gate

- Start the coverage gate at `>= 50%` or the current value, whichever is higher, and ratchet up. A target from the table above is a goal, not the first gate.
- Enable `@typescript-eslint/no-explicit-any` as `warn` first, and as `error` only on directories that are already clean.
- Pin third-party actions to a commit SHA. Pipeline ownership belongs to Gear.

## Report Template

```markdown
## Documentation Health Report

**Date:** YYYY-MM-DD
**Scope:** [Repository or module name]

### Summary

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| JSDoc Coverage | X% | 100% | OK/NG |
| Type Coverage | X% | 95% | OK/NG |
| Link Health | X/Y valid | 100% | OK/NG |
| any Count | X | 0 | OK/NG |

### Top Priorities

1. [File with most undocumented exports]
2. [File with most any types]
3. [Broken links to fix]

### Trend

| Week | JSDoc | Types | Links |
|------|-------|-------|-------|
| W1   | 80%   | 90%   | 98%   |
| W2   | 85%   | 92%   | 100%  |
| W3   | 88%   | 95%   | 100%  |
```
