# Logic Simplification Delta

Purpose: Zen equivalence contract for the `simplify` recipe. The transforms themselves (boolean-returning conditionals, redundant negation, nested ternaries, `else` after `return`, collapsed nesting) are model-known.

## Shape Thresholds

- Use a lookup or dispatch table only at 4+ states or branches; below that keep guards or a flat ternary.
- Replace a chained `filter`/`map` with a single pass only when a profile shows it matters.

## When NOT to Simplify

- If "verbose" version is clearer for domain context (don't sacrifice readability for terseness)
- If simplification changes evaluation order with side effects
- If tests assert on intermediate state (breaking tests isn't behavior-preservation)
- If the pattern is idiomatic in the project codebase (consistency wins)

Common false equivalences to reject:

- `?.` / `??` treat `null` and `undefined` alike; a strict `=== null` check does not.
- `||` replaces every falsy value (`0`, `''`, `false`); `??` does not.
- An object used as a dispatch table inherits prototype keys; an input such as `constructor` reaches a function instead of the default branch.

## Verification

Every simplification must:

1. Pass existing unit tests unchanged
2. Produce identical output for all input combinations (use property-based test if unsure)
3. Preserve short-circuit evaluation semantics
4. Preserve exception type and message
5. Not introduce new dependencies or imports

## Handoff

- Complexity-driven simplification (cognitive complexity > 15): pair with `/zen split` for function extraction
- Magic-number laden branches: pair with `/zen constants`
- Type-unsafe branches: may need `/quill` for stricter types first
