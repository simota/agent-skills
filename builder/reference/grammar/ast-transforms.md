# AST Design & Transformation

**Purpose:** Gates for choosing a transform framework and running code modifications safely. AST node design, visitor APIs, and codemod recipes are model-known.
**Read when:** Designing AST node types, writing a codemod, migrating a framework, or auditing existing AST-based tooling.

## Tree Mutability

| Situation | Choice |
|-----------|--------|
| One-shot codemod, build-time transform | Mutable |
| Long-lived editor buffer, refactoring with undo | Immutable with structural sharing |

## Roundtrip Fidelity

Roundtrip-safe means parse → transform → print leaves untouched code byte-identical. It is required for code that developers maintain.

| Tool | Language | Roundtrip |
|------|----------|-----------|
| `recast`, `jscodeshift` | JS/TS | Preserves formatting of untouched nodes |
| `ts-morph` | TS | Preserves via text edits; also type-aware, so renames follow the binding |
| `libcst` | Python | Full |
| SwiftSyntax | Swift | Full |
| `tree-sitter` | many | Concrete tree; edit the source by byte range |
| Babel generator, TypeScript printer, PHP-Parser standard printer | | **Not** safe: reformats untouched nodes |

**Rule:** if the target is developer-authored code, verify roundtrip fidelity on a test fixture before running at scale.

## Codemod Safety Gates

For every codemod:
1. Run on a test fixture with known before/after (≥3 pairs).
2. Run on a representative production file.
3. Diff the output against manual rewrite.
4. Run the test suite.
5. Run on 50+ representative files before 10000.
6. Only then apply at scale.

## Prohibitions

- No regex-based modification of code when an AST is available. Regex is acceptable for non-code text and for single-token transforms on an already tokenized stream.
- No rename without type or scope information when the name has more than one binding.
- No transform on a file that failed to parse: skip it or fail, never write the partial tree back.
- No hand-rolled traversal; use the framework visitor so JSX fragments, optional chaining, and decorators are covered.
- No mutation of siblings during their own visit; collect edits and apply them in a second pass.
- No dropped comments, and no broken source-map chain: each step consumes the upstream map.

## Checklist: Ship-Ready AST Transform

- [ ] Framework chosen with a stated roundtrip decision (preserve trivia / normalize)
- [ ] Type-awareness decision made (AST-only / semantic analysis)
- [ ] Node types identified and exhaustive visitor covers them
- [ ] Parse-error gate (skip or fail on unparseable files)
- [ ] Source-map chain verified if part of a pipeline
- [ ] Safety gates above passed
- [ ] Handoff to Shift for migration orchestration if codemod spans many files
