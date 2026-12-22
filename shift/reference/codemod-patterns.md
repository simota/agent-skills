# Codemod Patterns Reference

## Codemod Tools by Language

| Language | Tool | AST Library | Use for |
|----------|------|-------------|---------|
| JavaScript/TypeScript | jscodeshift | recast + ast-types | React migrations, API transforms (deep AST control); still the default for codemods that need imperative control |
| JavaScript/TypeScript | jssg (ast-grep JS) | ast-grep + Tree-sitter | Pattern-first rules, multi-language, typed DX; significantly faster on large repos than jscodeshift — preferred for repo-scale scans |
| JavaScript/TypeScript | **Codemod.com Studio + Hypermod** | jssg + jscodeshift hybrid | Visual authoring + managed run service |
| TypeScript | ts-morph | TypeScript Compiler API | Type-aware transforms, import rewriting |
| Python | LibCST | libcst | Concrete syntax tree preserving formatting |
| Go | go/ast + golang.org/x/tools | go/ast | Go API migrations |
| Rust | syn + quote | syn | Macro-based transforms |
| Multi-language | ast-grep | Tree-sitter | Pattern matching across languages, repo-scale scanning |
| Java / Kotlin / Python | **OpenRewrite** | Lossless Semantic Trees (LST) | High-fidelity Java/Kotlin transforms (Spring Boot 3→4, Jakarta namespace, dependency upgrades); operates on type-resolved semantic model, not raw AST — prefer over jscodeshift for JVM migrations. Run via `./mvnw rewrite:run`. Source: [OpenRewrite Docs](https://docs.openrewrite.org/) |

### How To Pick Between jscodeshift and ast-grep / jssg

| Signal | Reach for |
|--------|-----------|
| Need to **mutate** the AST with imperative logic (read X, decide, build new Y) | jscodeshift / ts-morph |
| Need to **match** a pattern across hundreds of files and rewrite a localised diff | ast-grep / jssg |
| Need to run the same transform across **JS, TS, Python, Go** with one tool | ast-grep (Tree-sitter-based) |
| Want a visual / managed runner so non-codemod-experts can review the diff | Codemod.com Studio + Hypermod |
| The framework ships an **official codemod** already (`react-codemod`, `vue-codemod`, `@next/codemod`, `npx sv migrate`, OpenRewrite recipes) | Use the official set first; reach for the tools above only for the residual delta |
| React 19 upgrade specifically | Use [codemod.com React 18→19 guide](https://docs.codemod.com/guides/migrations/react-18-19) — React team co-published official codemods there (`Context.Provider`, `forwardRef`, `useContext→use`) |

Tool workflow, dry-run, batching and idempotency → `reference/codemod-transformation.md`. Transform code is model-known; write it for the detected parser and framework version.

## React

- Class → function component: state, lifecycle and refs do not map one to one. `componentDidCatch` / error boundaries stay as classes. Review every converted effect's dependency list by hand.
- `useEffect` data fetching → `use()`: `use(promise)` needs a promise that is stable across renders (cached, or passed from a Server Component) and a Suspense boundary. A promise created during a Client Component's render re-suspends on every render, so this is not a mechanical rewrite.

## Vue 2 → 3

| Vue 2 | Vue 3 | Codemod complexity |
|-------|-------|--------------------|
| `data()` | `ref()` / `reactive()` | Medium |
| `computed: {}` | `computed(() => ...)` | Low |
| `watch: {}` | `watch(source, cb)` | Medium |
| `created/mounted` | `setup` body / `onMounted()` | Low |
| `$emit` | `defineEmits()` | Medium |
| `$refs` | `useTemplateRef()` (3.5+) | Low |
| Vuex | Pinia | High (different API) |
| `Vue.filter()` | Removed (use functions) | Low |
| `$on/$off/$once` | mitt / tiny-emitter | Medium |

## CJS → ESM

- JSON imports use `with { type: 'json' }`; the older `assert` form no longer parses in current Node.js.
- `__dirname` / `__filename` → `import.meta.dirname` / `import.meta.filename` (Node 20.11+ / 21.2+); below that, `fileURLToPath(new URL('./file', import.meta.url))`. `.pathname` breaks on Windows and on encoded characters.
- `require(dynamicPath)` becomes `await import()`, which makes the caller async.
- Published packages keep both `import` and `require` conditions in `exports` until consumers have moved; test for the dual-package hazard.

## JavaScript → TypeScript

1. **Infrastructure** — `allowJs: true`, `checkJs: false`, `strict: false`.
2. **Boundaries** — type external API responses and DB models first.
3. **Module by module** — leaves first.
4. **Strict** — one `strict` sub-flag per PR, then eliminate `any`.

Detail → `reference/language-migration.md`.

## API Version Migration

Translate between versions with an adapter at the boundary. Defaults invented for fields the old version lacked (for example a `createdAt` set to now) are data changes: list them in the migration doc. Deprecation headers and dates → `reference/deprecation-lifecycle.md` § HTTP Headers.

## Before/After Snapshot Comparison

Capture status, headers and body per endpoint before the migration and diff afterwards, ignoring volatile fields (timestamps, request IDs).

| Difference | Severity |
|------------|----------|
| Endpoint missing | critical |
| Status changed | high |
| Body changed | medium, unless the field is consumed |

Classification and the removal gate belong to the `verify` Recipe.
