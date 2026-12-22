# AI-Assisted Refactoring

Purpose: Use this file when Zen runs Multi-Engine or any AI-assisted refactoring workflow. It keeps the safety guardrails explicit.

## Contents
- [Hallucination Watchlist](#hallucination-watchlist)
- [Zen Guardrails](#zen-guardrails)
- [Target Metrics](#target-metrics)
- [AI-Authored Code Review](#ai-authored-code-review)

## Hallucination Watchlist

Check these explicitly after any AI-generated proposal:

| Risk | Typical symptoms |
|------|------------------|
| **Incorrect imports** | Non-existent modules, wrong API versions, broken moved symbols |
| **Edge-case mishandling** | Added or removed null checks, boundary-condition drift |
| **Overzealous optimization** | Behavior changed in the name of cleanliness or performance |
| **Behavioral modification** | Tests pass but domain semantics or error handling changed |
| **Context loss** | Historical comments removed or legacy constraints ignored |

## Zen Guardrails

### Multi-Engine mitigation

1. Run `3` independent proposals.
2. Use the `Compete` merge strategy.
3. Score on `readability`, `consistency`, and `change volume`.
4. Keep a human review gate before adoption.

### Additional safety rules

- Keep each AI-assisted change to `<=200 LOC` and `1 PR = 1 change`.
- Run static analysis in the verification path.
- Compare Before/After metrics, not just prose claims.
- Prepare rollback support for risky migrations, including feature-flag fallback when appropriate.
- Keep AI changes structural. Humans decide domain-logic changes.
- Start from non-critical utilities before higher-risk modules.
- Run the relevant local test suite before merge.

## Target Metrics

| Metric | Target |
|--------|--------|
| Cyclomatic complexity reduction | `15-25%` |
| Duplicate-code reduction | Measurable decrease |
| Post-refactor bug rate | No worse than non-refactored code |
| LOC per change | `<=200` |

## AI-Authored Code Review

The review rules (behavioral vulnerabilities, session smells, Locality of Behaviour, YAGNI, Rule of Three, tautological tests) are in the `zen/SKILL.md` Core Contract. Evidence and thresholds behind them:

- **Vulnerability rate**: 45% failure rate in security tests; 2.74× more vulnerabilities than human-written code (Veracode 2025). Treat AI-authored code with the same scrutiny as untrusted external contributions. LLMs reproduce leaked stack traces, in-loop fetches, and concatenated SQL because training-data frequency beats correctness, not because they are safe.
- **Over-specified project memory** threshold: >200 lines, so important rules are buried. [Source: code.claude.com/docs/en/best-practices]
- **Locality of Behaviour** applies especially when the duplicate count is `< 3` or the would-be helper has one caller. [Source: htmx.org/essays/locality-of-behaviour/]
- **Tautological tests**: tag any such test for replacement before considering the refactor behaviour-preserving; the six canonical patterns come from `radar`.
- **Dead code tooling** -> `dead-code-detection.md`.
