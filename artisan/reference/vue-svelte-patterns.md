# Vue 3 & Svelte 5 Patterns

Version status, migration traps, and adoption gates. Composition API and Runes basics are model-known.

---

## Vue

- Stable line: 3.5.x. Use Reactive Props Destructure, `useTemplateRef`, `useId`, lazy hydration, `onWatcherCleanup()`, and `<Teleport defer>`.
- 3.6 is a release candidate (3.6.0-rc.20, 2026-12-18). Do not move a production app to it without approval.

### Vapor Mode (3.6) Limits

- `<script setup>` only — the Options API is **not supported** in Vapor components.
- Not supported: `getCurrentInstance()`, lifecycle events subscribed to from outside, global properties.
- Custom directives use a modified interface requiring reactive getters.
- **Opt-in per component**: Vapor and VDOM components mix freely in the same app.

---

## Nuxt

- Nuxt 3 reached end of life on 2026-07-31 and gets no security patches: propose migration to Nuxt 4 (`Shift`). Nuxt 5 is in alpha.
- Nuxt 4 uses the `app/` directory; the flat Nuxt 3 structure still works.
- `useFetch`/`useAsyncData` calls with the same key **share data** across components and clean up on unmount.
- Separate generated TS projects for app / server / shared / builder may surface type issues that Nuxt 3 hid.
- Nuxt 2 compat is removed from `@nuxt/kit` (module-author impact).

---

## Svelte 5

| Svelte 4 | Svelte 5 | Notes |
|-----------|----------|-------|
| `export let prop` | `let { prop } = $props()` | Props via Runes |
| `$:` reactive | `$derived()` / `$effect()` | Explicit reactivity |
| `<slot>` | `{@render children()}` with Snippets | Type-safe composition |
| `on:click={handler}` | `onclick={handler}` | Standard DOM event attributes |
| `createEventDispatcher()` | Callback props | Pass functions as props |
| Stores (`$store`) | `$state` + context | Runes replace most store patterns |

Use `$bindable` for two-way binding and `$state.raw` for large data that is replaced, not mutated.

### SvelteKit

SvelteKit 3 traps (`npx sv migrate sveltekit-3` from the latest 2.x):

- `$app/stores` is removed; use `$app/state` without the `$` prefix. `$app/environment` is `$app/env`.
- `svelte.config.js` is not supported; options move into the `sveltekit()` plugin in `vite.config.js`.
- `$lib` becomes `#lib` through `package.json` `imports`.
- Minimums: Node 22.17, TypeScript 6, Svelte 5.57.1, Vite 8.

Remote Functions are still experimental ("subject to change without notice") and need `experimental.remoteFunctions: true`: Ask First before using them in production code. A client-requested query `refresh()` requires explicit server permission.

**Source:** [Vue releases](https://github.com/vuejs/core/releases) · [Nuxt roadmap](https://nuxt.com/docs/4.x/community/roadmap) · [Svelte 5 Migration Guide](https://svelte.dev/docs/svelte/v5-migration-guide) · [SvelteKit 3 migration](https://svelte.dev/docs/kit/migrating-to-sveltekit-3) · [SvelteKit Remote Functions](https://svelte.dev/docs/kit/remote-functions)
