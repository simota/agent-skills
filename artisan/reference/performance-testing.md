# Performance & Testing

Targets, test-layer choice, and RSC testing rules for Artisan components. Tool setup and standard test syntax are model-known; follow the versions installed in the project.

---

## 1. Targets

| Metric | Target |
|--------|--------|
| **LCP** | < 2.5s |
| **INP** | < 200ms |
| **CLS** | < 0.1 |

| Performance budget | Recommended limit |
|------|-------------------|
| Total page weight | < 1.5MB |
| JavaScript bundle | < 300KB |
| Time to Interactive | < 3.5s |
| HTTP requests | < 50 |

- LCP image: high fetch priority, never lazy-loaded. Every image has explicit dimensions.
- Virtualize lists of 100+ items.
- Prefetch critical paths only; load third-party scripts lazily.
- Lab results are not field results: report RUM separately.

---

## 2. Test Layers

| Layer | Tool | Volume | Target |
|-------|------|:---:|--------|
| **Static Analysis** | ESLint, TypeScript | Always | Type errors, lint rules |
| **Unit Test** | Vitest | Few | Pure functions, business logic |
| **Component Test** | Vitest + Testing Library | **Many** | Component behavior |
| **Integration Test** | Vitest + Testing Library | **Most** | Multi-component interactions |
| **Visual Test** | Chromatic / Percy | Medium | Visual regressions |
| **E2E Test** | Playwright | **Few** | Revenue-critical paths only: signup → purchase → payment confirmation |

Test user-visible behavior: `getByRole` first and `getByTestId` last, `userEvent.setup()` instead of `fireEvent`, MSW instead of broad mocks, no blanket snapshots.

---

## 3. RSC Testing

| Component Type | Testing Method |
|---------------|---------------|
| Sync Server/Client Component | Vitest + Testing Library |
| Async Server Component | **Playwright E2E** (Vitest does not support async Server Components) |
| Server Actions | Vitest unit test (call function directly), valid and invalid input |
| Server → Client data flow | E2E with Playwright |
| App Router navigation / pending state | Playwright; Vitest's jsdom does not run the navigation runtime |

---

## 4. Storybook Integration

- Run component tests inside Storybook through `@storybook/addon-vitest` (Vitest 3.0+, Vite-based framework; Next.js projects need `@storybook/nextjs-vite`). It replaces `@storybook/experimental-addon-test`.
- Reuse stories in plain Vitest tests with `composeStories`.

**Source:** [Next.js: Vitest guide](https://nextjs.org/docs/app/guides/testing/vitest) · [Storybook Vitest addon](https://storybook.js.org/docs/writing-tests/integrations/vitest-addon) · [web.dev CWV](https://web.dev/articles/vitals)
