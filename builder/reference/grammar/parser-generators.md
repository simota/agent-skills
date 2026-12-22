# Parser Generator Selection

**Purpose:** Decision framework for picking a parser generator (or hand-written recursive descent) for a new grammar. Grammar theory and generator syntax are model-known.
**Read when:** Designing a parser for a DSL, config file, query language, or programming language; reviewing an existing parser; selecting tooling for a new project.

## Decision Matrix

| Tool | Grammar class | Target | Error messages | Incremental | When to pick |
|------|---------------|--------|----------------|-------------|--------------|
| Hand-written RD | LL(k) | any | Excellent | N/A | Production compilers, small grammars, best diagnostics |
| tree-sitter | LR(1)+recovery | any (C core) | Good (error nodes) | Yes | Editor tooling, syntax highlighting, IDE features |
| ANTLR4 | LL(*) | JVM/JS/Python/Go/C#/... | Good | No | Multi-target, rich tooling, visual grammar dev |
| Chevrotain | LL(k) | JS/TS | Excellent (built-in recovery) | Partial | TypeScript projects, no codegen preference |
| peggy | PEG | JS/TS | OK | No | Rapid prototyping, ordered-choice grammars |
| nearley | Earley | JS | OK | No | Ambiguous grammars, natural-language-ish |
| Lezer | LR + recovery | JS/TS | Good (error nodes) | Yes | The editor is CodeMirror 6 |
| Menhir | LR(1) | OCaml | Excellent | No | ML-family languages |
| Lark | Earley/LALR/CYK | Python | Good | No | Python ecosystem, ambiguity tolerance |
| pest / lalrpop | PEG / LR(1) | Rust | OK | No | Rust projects |
| Yacc/Bison | LALR(1) | C | Poor | No | Legacy C only; avoid for new projects |

Choice order:

1. Untrusted network input → linear-time regex plus a hardened parser (hand-written RD or tree-sitter), with depth and size limits.
2. Editor or IDE tooling → tree-sitter (Lezer for CodeMirror).
3. Several target languages → ANTLR4.
4. Diagnostics matter most → hand-written RD.
5. Ambiguous grammar → Earley (nearley, Lark, Marpa).
6. Otherwise the generator of the project's language; small LL(1) grammars stay hand-written.

Do not use a parser generator for binary formats, for grammars that need lexer-parser feedback loops, or when the AST needs custom allocation.

## Version Traps

- **tree-sitter:** the ABI version of the generated parser must match the runtime and every binding. Pin CLI, runtime, and grammar packages together.
- **ANTLR4:** since 4.13 the Go runtime lives at [github.com/antlr4-go/antlr](https://github.com/antlr4-go/antlr).
- **PEG engines:** a shorter alternative placed before a longer one silently shadows it. Most reject left recursion.
- **LL engines:** left recursion must be rewritten; ANTLR4 rewrites only direct left recursion.

## Checklist: Ship-Ready Parser Design

- [ ] Grammar class classified (regular / LL / LR / PEG / Earley / unrestricted)
- [ ] Engine chosen with decision-matrix justification
- [ ] Ambiguities resolved (grammar refactor, precedence declaration, or accepted as Earley multi-parse)
- [ ] Left recursion handled (LR engine or rewritten for LL)
- [ ] Lexer modes / context-sensitivity documented
- [ ] Error-recovery strategy documented
- [ ] Sample diagnostic for three most common errors
- [ ] Incremental parsing decision (yes / no)
- [ ] Roundtrip fidelity decision (preserve trivia / normalize); see `ast-transforms.md`
- [ ] Test corpus ≥3 positive / ≥3 negative per production
- [ ] Performance budget stated (tokens/sec or µs/call)
