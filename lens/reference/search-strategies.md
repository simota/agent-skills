# Search Strategies Reference

## Multi-Layer Search Architecture

Lens uses a 5-layer search approach. Execute from the top layer down, drilling deeper as needed. When LSP is available, Layer 3a is preferred over Layer 3b.

```
Layer 1:  Structure Search ──── Fastest, broadest (directories, file names)
Layer 2:  Keyword Search ────── Targeted narrowing (domain, technical terms)
Layer 3a: LSP Navigation ────── Type-aware symbol lookup (go-to-definition, find-references)
Layer 3b: Reference Search ──── Grep-based relationship tracking (import/export/calls)
Layer 4:  Contextual Read ───── Deep understanding (file content analysis)
```

### LSP vs Grep Decision

| Situation | Preferred Layer |
|-----------|----------------|
| LSP available + typed language | Layer 3a (zero false positives) |
| LSP available + dynamic language | Layer 3a first, Layer 3b to catch dynamic dispatch |
| No LSP / LSP errors | Layer 3b (grep fallback) |
| Cross-repo / monorepo boundary | Layer 3b (LSP may not span repos) |

---

## Layer 1: Structure Search

Grasp the layout first: directories, file-name patterns, manifests, config files.

---

## Layer 2: Keyword Search

### Purpose
Narrow down to specific features or implementations.

### Keyword Selection

Search domain words, technical words, and vendor names together (authentication: `auth`, `login`, `session`, `jwt`, `oauth`), and use the detected framework's routing convention for entry points.

---

## Semantic Search Enhancement

### Purpose
Complement keyword search with meaning-based retrieval when exact identifiers are unknown.

### When to Use

| Situation | Use Semantic Search? |
|-----------|---------------------|
| Natural language query ("where is auth handled?") | Yes — semantic search understands intent |
| Exact symbol name known (`loginUser`) | No — grep/LSP is faster and precise |
| Conceptual exploration ("error handling patterns") | Yes — finds related code across naming conventions |
| Investigation stall after 2 keyword iterations | Yes — recovers results keyword search missed |

### Tooling

Use the semantic search available in the session (MCP server or IDE integration); do not assume a specific product is installed.

### Performance

Cursor benchmarks show semantic search achieves 12.5% higher accuracy than grep alone (range 6.5–23.5% depending on model). Hybrid approach (grep + semantic + LSP) performs best. [Source: cursor.com/blog/semsearch]

### Integration with Layer Architecture

Semantic search is a cross-cutting enhancement, not a replacement layer:
- **Augments Layer 2**: Find files by meaning when keywords require guessing exact identifiers
- **Augments Layer 3b**: Discover semantic relationships that string matching misses
- **Does not replace Layer 3a**: LSP remains authoritative for typed symbol navigation

---

## Layer 3a: LSP Navigation

### Purpose
Type-aware, AST-accurate symbol navigation. Zero false positives for typed languages.

### Methods

| Operation | What It Reveals | When to Use |
|-----------|----------------|-------------|
| Go-to-definition | Where a symbol is defined | Tracing imports, finding source of truth |
| Find-references | All usage sites of a symbol | Understanding impact, dependency mapping |
| Workspace symbol search | Symbols matching a query across the project | Feature discovery by type/function name |
| Hover / type info | Type signatures, documentation | Quick understanding without reading full file |

### Advantages Over Grep

- **No false positives**: `User` in grep matches comments, strings, variable names; LSP only finds the actual type
- **Rename-safe**: Tracks the semantic symbol, not the string
- **Cross-file resolution**: Follows re-exports, barrel files, and aliased imports automatically
- **Dynamic language caveat**: LSP in Python/JS/Ruby may miss dynamically dispatched calls; supplement with Layer 3b grep

### When to Fall Back to Layer 3b

- LSP is not configured or returns errors
- Investigating string-based dispatch (event names, route strings, DI tokens)
- Cross-repository boundaries in monorepos
- Searching for patterns rather than specific symbols (e.g., "all functions that call `db.query`")

---

## Layer 3b: Reference Search

### Purpose
Track inter-module dependencies and call chains.

### Call Graph Construction Procedure

```
1. Identify target function
   e.g., `loginUser()` in `src/services/authService.ts`

2. Search for callers (upward)
   Grep "loginUser\(" → List of calling files

3. Read callees (downward)
   Read authService.ts → Extract function calls within loginUser()

4. Repeat
   Apply same procedure for each callee (usually 2-3 levels is sufficient)
```

---

## Layer 4: Contextual Read

Read imports and exports first (dependencies, public API), then the main structure, then detailed logic only where needed. Test files show expected behavior and edge cases.

---

## Recommended Search Sequences by Investigation Type

### "Does X exist?"
```
Layer 1 → Glob for file name search
Layer 2 → Grep for keyword search
Layer 4 → Read found files to confirm
→ Existence verdict + implementation depth assessment
```

### "How does X flow?"
```
Layer 2 → Grep for entry point search
Layer 4 → Read entry point to confirm
Layer 3 → Grep for call chain tracking
Layer 4 → Read each step for detail
→ Flow diagram + step table
```

### "What is the structure of this repo?"
```
Layer 1 → Directory structure scan
Layer 1 → Manifest reading
Layer 2 → Pattern detection
Layer 4 → Representative file sampling
→ Structure map + convention guide
```

### "Where does data go?"
```
Layer 2 → Grep for type/model definition search
Layer 3 → Grep for usage tracking
Layer 4 → Read transformation logic
→ Data lifecycle diagram
```

---

## Stall Protocol (Full Detail)

When investigation stalls (no new findings after 2 search iterations):

1. Document what was searched and what was not found.
2. Broaden the search strategy (next layer above); if semantic code search is available, try meaning-based queries — they recover what keyword search misses when identifiers are unknown.
3. Cross-reference: find where key types/functions are *used*, not only defined — this reveals dependencies keyword search misses.
4. Go multi-hop: follow dependency chains across files (A imports B, B calls C, C writes D) — 2-3 hop traces uncover relationships invisible to single-file analysis.
5. Re-decompose the question if the original SCOPE was vague — converting an underspecified question into precise sub-questions after light pre-exploration measurably improves investigation success.
6. Still stalled → REPORT `Status: PARTIAL` with the "What I didn't find" section and alternative angles or agents (Scout for bugs, Trail for history).
