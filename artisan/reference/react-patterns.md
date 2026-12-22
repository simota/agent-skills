# React Patterns & Server Components

Version traps, server/client boundary rules, and library selection for Artisan. Standard hook usage is model-known.

---

## Security

CVE-2025-55182 (React2Shell, CVSS 10.0) affects 19.0.0, 19.1.0–19.1.1, and 19.2.0 — unauthenticated RCE via unsafe deserialization in Server Actions. Fixed in 19.0.1+, 19.1.2+, 19.2.1+ (Next.js 15.0.5 / 15.1.9 / 15.2.6 / 15.3.6 / 15.4.8 / 15.5.7 / 16.0.7+ per release line).

Those versions close only CVE-2025-55182. Later RSC and Next.js advisories need newer releases: use the latest patch of the installed React line, and Next.js 16.5.2+ (Active LTS) or 15.5.31+ (Maintenance LTS); other Next.js lines get no security fixes. [Source: nextjs.org/blog/december-2026-security-release]

Next.js Proxy (formerly middleware) is not an authorization boundary: authorize in Server Components, Server Actions, Route Handlers, or a data access layer.

---

## React 19 Version Traps

| Change | Migration |
|--------|-----------|
| `forwardRef` deprecated | Use `ref` as a regular prop |
| `Context.Provider` deprecated | Use `<MyContext>` directly as the provider |
| `ref` callbacks get cleanup | Return a cleanup function from ref callbacks |
| `<ViewTransition>`, `addTransitionType`, Fragment refs | Stable since 19.3 (experimental before); DOM only |
| `<Activity mode="visible \| hidden">` | `hidden` unmounts effects and defers updates while keeping state |
| `useEffectEvent` | Never add the result to a deps array; the hooks lint plugin ignores it |
| `cacheSignal()` (RSC) | Pass to `fetch` to cancel deduped requests when the render ends |
| Strict Mode hydration (19.3) | Effects are double-invoked during hydration too |

---

## React Compiler (v1.0)

- New code: skip `useMemo`/`useCallback` entirely.
- Existing manual memoization: safe to keep. Removing it may change compilation output — test before removing.
- Requires Rules of React compliance (pure render, no side effects during render).
- Opt-out directive: `"use no memo"` at file/function level.
- Pin to exact version (`--save-exact`) if test coverage is thin — memoization behavior may shift between minor versions.
- The compiler lint rules ship in `eslint-plugin-react-hooks`; `eslint-plugin-react-compiler` is superseded.
- Next.js 16+: `reactCompiler: true` in `next.config.ts` (opt-in; requires `babel-plugin-react-compiler`). Expo SDK 54+: enabled by default. React 17/18 need `react-compiler-runtime`.

---

## Server Components (RSC)

- Push `'use client'` to interactive leaves, never a wrapper or layout; compose server children through `children`.
- Isolate slow fetches with Suspense; no page-level `await` that blocks the shell and no `await` in layouts.
- Fetch in parallel with `Promise.all`; pass only the needed fields across the boundary.

### Server Actions vs Route Handlers

| Use case | Server Actions | Route Handlers |
|----------|:---:|:---:|
| Form mutations | ✅ | — |
| UI data changes | ✅ | — |
| Public API / Webhooks | — | ✅ |
| Large file uploads | — | ✅ |
| External service calls | — | ✅ |

### Next.js 16 — Cache APIs and Migration Traps

| API | Runtime | Behavior |
|-----|---------|----------|
| `revalidateTag(tag, profile)` | Server Functions, Route Handlers | SWR semantics; recommended profile `'max'`. Single-arg form is deprecated. From a Route Handler, `{ expire: 0 }` expires immediately. |
| `updateTag(tag)` | Server Actions only | Read-your-writes — invalidates and reads fresh data in the same request. Use for forms/settings where users must see their change. |
| `refresh()` | Server Actions only | Refreshes **uncached** data only; does not touch cache. Complement to client `router.refresh()`. |

- `middleware.ts` → **`proxy.ts`** (Node.js runtime; old name deprecated).
- `params` / `searchParams` props and `cookies()` / `headers()` / `draftMode()` are **async** — `await` is required.
- `experimental.ppr` and `experimental.dynamicIO` flags removed; PPR is integrated into Cache Components.
- Turbopack is the **default bundler**; `--webpack` opts out in 16.x only. Next.js 17 (planned for early 2027) removes webpack support, so do not add new webpack-only configuration.
- Min Node.js 20.9, TypeScript 5.1.

---

## Form Handling Selection Guide

| Criteria | React Hook Form | React 19 Native | Conform | TanStack Form v1 |
|----------|:---:|:---:|:---:|:---:|
| Large/complex forms | ✅ | — | — | ✅ |
| Server Actions first | △ | ✅ | ✅ | — |
| Works without JS | — | ✅ | ✅ | — |
| Dynamic field arrays | ✅ | manual | ○ | ✅ |
| UI library integration | ✅ | — | — | ✅ |
| Type-safe field paths | — | — | — | ✅ |
| Cross-framework | React only | React only | React only | React/Vue/Angular/Solid/Lit |

**Recommendations:** Complex forms → RHF + Zod v4 / Simple + Server Actions → React 19 native / Remix/Next.js PE → Conform / Dynamic/nested or cross-framework → TanStack Form v1

**Schema validation:** Zod v4 by default (RHF, tRPC, Drizzle ecosystem), `"zod/mini"` for edge/client bundles; Valibot for edge functions where bundle size dominates; ArkType for advanced type inference and runtime generics.

**Source:** [React versions](https://react.dev/versions) · [React 19.3](https://react.dev/blog/2026/09/09/react-19-3) · [React Compiler v1.0](https://react.dev/blog/2025/10/07/react-compiler-1) · [Next.js 16 Upgrade Guide](https://nextjs.org/docs/app/guides/upgrading/version-16) · [`revalidateTag`](https://nextjs.org/docs/app/api-reference/functions/revalidateTag) · [Next.js webpack deprecation](https://nextjs.org/blog/deprecating-webpack-support-as-nextjs-moves-to-turbopack) · [TanStack Form v1](https://tanstack.com/blog/announcing-tanstack-form-v1) · [Zod v4](https://zod.dev/v4)
