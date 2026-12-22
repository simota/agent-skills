# State Management Decision Guide

State classification, tool selection framework, RSC-era patterns, and anti-patterns.

---

## 1. State Classification

| Type | Description | Recommended Tool |
|------|-------------|-----------------|
| **Remote State** | API/DB data; needs fetch, cache, sync | TanStack Query v5 / SWR |
| **URL State** | UI state reflected in URL params | nuqs v2 / searchParams |
| **Local State** | Scoped to a single component | `useState` / `useReducer` |
| **Shared State** | Shared across distant components | Context (few) → Zustand (many) |

---

## 2. Decision Flowchart

```
Need state?
├── Server data? → TanStack Query / SWR
├── Should reflect in URL? → nuqs / useSearchParams
├── Single component? → useState / useReducer
└── Shared across components?
    ├── 2-3 levels of parent-child? → Props drilling (OK)
    ├── 1-2 concerns? → React Context
    └── 3+ concerns or high-frequency updates? → Zustand
```

---

## 3. Library Selection

| Library | Good fit | Poor fit |
|---------|----------|----------|
| **Zustand v5** | Default for shared React client state. Lightweight, selective re-renders, uses native `useSyncExternalStore`. Bundle ~1KB | Server data, RSC-only trees |
| **TanStack Query v5** | Standard for server state. Auto cache/dedup/invalidation, stable Suspense, 20% smaller than v4 | Pure client state |
| **Jotai v3** | Fine-grained atom reactivity, many derived/computed values, Suspense-friendly. v3 requires React 18+, is ESM only, moves `atomFamily` to the `jotai-family` package, and removes `loadable` (use `unwrap`) | Simple global state, server data |
| **Redux Toolkit + RTK Query** | Large enterprise apps, strict architecture, DevTools/time-travel required, built-in optimistic updates + websocket streaming + OpenAPI codegen | Small-to-mid apps, simple state |
| **XState v5** | Complex state machines (auth flows, multi-step forms, video/recording, onboarding). `setup()` + `createMachine`, fully type-safe, no Redux dep | Single-axis on/off state |
| **React Context** | Theme, locale, low-frequency updates | High-frequency state, large consumer trees |
| **Recoil** | ⚠️ **Archived January 1, 2025** — do not use for new projects | — |
| **Pinia (Vue)** | Default Vue 3 store. Setup or Option style. Devtools, plugins | Vue 2 (use Pinia v2.x) |
| **Pinia Colada (Vue)** | Server state for Vue/Nuxt apps — TanStack-Query-equivalent companion to Pinia | Pure client state (use Pinia core) |
| **nuqs v2** | URL-as-state (filters, pagination, tabs) in Next.js App Router | Non-URL local state |
| **Signals (TC39 Stage 1)** | Cross-framework reactive primitive — Solid 2, Angular, Vue, Svelte 5 runes, and Preact Signals converge here | Not yet a standalone runtime choice in React (use React Compiler) |

---

## 4. TanStack Query v5

### Migration from v4

| v4 | v5 | Notes |
|----|-----|-------|
| `onSuccess`/`onError`/`onSettled` in `useQuery` | **Removed** | Use `useEffect` or handle in `queryFn` |
| `cacheTime` | `gcTime` | Renamed for clarity |
| `isLoading` (first load only) | `isPending` | `isLoading` = `isPending && isFetching` |
| `useQuery({ queryKey, queryFn })` | Same | Object syntax only (no positional args) |

## 5. Zustand v5 Patterns

Split stores by concern and subscribe only to the needed values.

### v5 migration gotchas

| Change | Impact | Fix |
|--------|--------|-----|
| `create((set) => …)` curry | TS inference broke for some patterns | Use `create<State>()((set) => …)` (extra `()`) |
| Selector returning new reference | Can cause **infinite loops** under React 18's stricter equality | Wrap with `useShallow(selector)` or use `createWithEqualityFn` |
| `setState({}, true)` (replace flag) | Used to silently accept partial state | Now type-checked — must pass a **complete** state object |
| Custom equality function in `create` | Removed from default `create` | Import `createWithEqualityFn` from `zustand/traditional` |
| `use-sync-external-store` | Removed as direct dep | Now a peer dep — install if you support React 17 (not recommended) |

---

## 6. Signals Model

| Concept | Solid | Vue 3.5+ | Svelte 5 | Preact | React (via Compiler) |
|---------|-------|----------|----------|--------|----------------------|
| Atomic state | `createSignal()` | `ref()` / `shallowRef()` | `$state()` | `signal()` | `useState()` (auto-memoized) |
| Derived | `createMemo()` | `computed()` | `$derived()` | `computed()` | derived in render (auto-memoized) |
| Effect | `createEffect()` | `watchEffect()` / `watch()` | `$effect()` | `effect()` | `useEffect()` (+ `useEffectEvent`) |

When designing reactive state for code likely to outlive framework choices, model in this primitive form (atomic getter/setter, derived, effect) so migration is mechanical.

---

## 7. Anti-Patterns

| # | Anti-pattern | Problem | Fix |
|---|-------------|---------|-----|
| 1 | Server data in Zustand/Redux | Manual cache/sync/dedup reimplementation | Delegate to TanStack Query |
| 2 | Monolithic Context | Unrelated updates re-render all consumers | Split Context by concern |
| 3 | Providers Hell (5+ nested) | Poor readability, hard to debug | Consolidate with Zustand or compose utility |
| 4 | Over-globalizing local state | Modal open/close in global store | Component-level `useState` |
| 5 | `useState` + `useEffect` for URL sync | Sync bugs | nuqs / useSearchParams |
| 6 | Client-only data in RSC era | Ignores server-side benefits | Read in RSC, client stores for interactive parts only |
| 7 | `onSuccess` callbacks in v5 queries | Removed API — silent failures | Move logic to `queryFn` or use `useEffect` on `data` |

**Source:** [TanStack Query v5 Migration](https://tanstack.com/query/latest/docs/framework/react/guides/migrating-to-v5) · [`useSuspenseQuery`](https://tanstack.com/query/latest/docs/framework/react/reference/useSuspenseQuery) · [nuqs Docs](https://nuqs.47ng.com/) · [Announcing Zustand v5](https://pmnd.rs/blog/announcing-zustand-v5/) · [Zustand v5 Migration](https://zustand.docs.pmnd.rs/migrations/migrating-to-v5) · [RTK Query Overview](https://redux-toolkit.js.org/rtk-query/overview) · [Jotai v3 Migration](https://github.com/pmndrs/jotai/blob/main/docs/guides/migrating-to-v3.mdx) · [TC39 Signals Proposal](https://github.com/tc39/proposal-signals) · [Recoil archived (2025-01-01)](https://github.com/facebookexperimental/Recoil)
