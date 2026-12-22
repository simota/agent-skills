# Regex Safety & ReDoS Prevention

**Purpose:** Gates for regular expressions that are correct, safe on untrusted input, and portable across engines. Regex syntax and backtracking theory are model-known.
**Read when:** Writing, reviewing, or auditing any regex — especially one that touches user input, log lines, request headers, or file contents of unknown origin.

## Detection Heuristic

A regex on a backtracking engine is a ReDoS candidate when a quantified subexpression can match the empty string, or overlaps with its sibling under a parent quantifier: `(a+)+`, `(a|ab)*`, `(\w|\d)*`, `(.*)*`. Assume the codebase is vulnerable until a tool says otherwise; ReDoS auditing is a default CI gate, not an opt-in.

**Rule of thumb:** if the input can come from a network adversary, use a linear-time engine. If a backtracking engine is unavoidable, enforce a hard timeout, cap the input length, and audit every pattern.

## Engine Support

| Engine | Linear time | Atomic group `(?>...)` | Possessive `a++` | Timeout |
|--------|-------------|------------------------|------------------|---------|
| RE2, Go `regexp`, RE2J | Yes | N/A | N/A | not needed |
| Rust `regex` | Yes (no lookaround, no backreferences) | N/A | N/A | not needed |
| .NET | `RegexOptions.NonBacktracking` (.NET 7+) | Yes | No | `MatchTimeout` |
| PCRE / Perl | No | Yes | Yes | backtrack limit |
| Java | No | Yes | Yes | none in stdlib; use RE2J |
| Ruby | Memoized for many patterns since 3.2 | Yes | Yes | `Regexp.timeout` (3.2+) |
| Python `re` | No | 3.11+ | 3.11+ | none; run in a subprocess |
| ECMAScript | No | No, including `/v` | No | none; use a Worker or the `re2` package |

## Detection Tools

| Tool | Notes |
|------|-------|
| `redos-detector` (JS/TS) | Per-pattern **score**; ESLint plugin available. Primary gate |
| `recheck` (JS) | Hybrid static + fuzzing; second opinion |
| `regexploit` (Python) | Emits a concrete attack string |
| Semgrep `detect-redos`, ESLint `security/detect-unsafe-regex` | Light backstop |
| `safe-regex` | Star-height heuristic with many false negatives; never the only gate |

### `redos-detector` Score Gate

The score is the maximum number of backtracks a worst-case input can force.

| Score | Action |
|-------|--------|
| `1` | Safe to ship |
| `2-5` | Document the input length cap; safe behind a timeout |
| `6-100` | Rewrite, atomic-group, or move to a linear-time engine |
| `> 100` | **Block** — treat as a CVE-class finding |

Gate the build on detection; the reviewer justifies any exception and attaches the score of the regex left in place.

## Portability Traps

- Never build a pattern from user input without escaping: `RegExp.escape()` (ES2025) or the engine's equivalent.
- Unicode mode is opt-in in ECMAScript (`/u`, `/v`) and Java (`UNICODE_CHARACTER_CLASS`). Property escapes depend on the Unicode version the engine bundles, so new scripts can silently miss.
- Count visible characters with grapheme segmentation (`Intl.Segmenter`, `\X`), not regex length.
- Normalize input (NFC) at ingest before matching.
- Lookbehind width rules differ; keep it fixed-width.

## Do Not Use Regex For

HTML/XML, JSON, URLs, or programming languages: use a parser (`parser-generators.md`). For email, use the WHATWG form pattern or a bare `@` check plus a confirmation mail, never an RFC 5322 regex.

## Checklist: Ship-Ready Regex

- [ ] Engine target declared (RE2 / PCRE / ECMAScript / …)
- [ ] Input trust level declared (trusted / untrusted)
- [ ] ReDoS analysis complete (no nested quantifier / overlapping alternation / quantified-quantifier)
- [ ] Complexity class documented (O(n) / O(n·m) / O(n²) / exponential)
- [ ] Worst-case pumping string documented
- [ ] Unicode posture declared (`/u` flag, property escapes, grapheme handling)
- [ ] ≥3 positive, ≥3 negative, ≥1 worst-case test input
- [ ] Timeout enforced if backtracking engine + untrusted input
