# Bolt React Performance Patterns

Purpose: Bolt decision contract for React rendering work. `memo`, `useMemo`, `useCallback`, `lazy`, context splitting, virtualization, and debounce syntax are model-known.

## React Compiler Decides The Approach

Check first whether the project enables React Compiler (`reactCompiler: true` in Next.js, or the Babel/SWC plugin).

- **Compiler on:** do not add manual `useMemo` / `useCallback` / `React.memo`, and remove existing ones only with a profiler trace before and after. Exceptions are proven expensive synchronous work and values passed to non-React consumers. A component the compiler skips usually breaks the Rules of React; fix that cause.
- **Compiler off:** memoize only where the profiler shows wasted commits.
- **Lint in both cases:** `eslint-plugin-react-hooks` carries the compiler diagnostics in its `recommended` preset ([reference](https://react.dev/reference/eslint-plugin-react-hooks)). It replaces the separate `eslint-plugin-react-compiler`, which can be removed.

Meta reports up to 12% faster initial loads and more than 2.5x faster interactions on the Meta Quest Store after enabling the compiler. Treat these as one product's result, not a forecast.

## Order Of Work

1. Remove request waterfalls.
2. Move state down, or pass `children`, so fewer components render at all. The compiler optimizes how components render, not whether they do.
3. Split contexts by update frequency; separate state from dispatch.
4. Virtualize long lists and split code by route.
5. Add manual memoization last, under the rule above.

## Traps

- A debounced callback recreated on every render never debounces; keep it stable and cancel it on unmount.
- Virtualization breaks in-page find and can break screen-reader list semantics. Check both.
- A lazily loaded above-the-fold component moves the cost into LCP.
