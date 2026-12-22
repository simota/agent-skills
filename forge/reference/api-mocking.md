# Forge API Mock Patterns

> Purpose: choose the lightest mock strategy that still supports the prototype’s learning goal. MSW, fetch-stub, and `json-server` syntax is model-known.

## Strategy Selection

| Strategy | Pick when | Skip when |
|----------|-----------|-----------|
| Inline mock (`Promise` with a delay) | One component, one or two calls, throwaway | Tests or a second consumer need the same data |
| MSW handlers | Network behavior is part of the flow, or handlers will be shared by dev and tests | The project has no browser or Node test runtime |
| `json-server` | A non-JavaScript client or a second process needs a CRUD API | The flow needs custom status codes or auth behavior |

## Rules

- Keep handlers in `mocks/handlers.ts` as the single source for dev and test. Reuse them; do not add ad-hoc fetch stubs beside them.
- Match the installed MSW major. MSW 3 is ESM-only, needs Node.js 22 or later, and has dedicated entry points (`msw/http`, `msw/browser`, `msw/node`). MSW 2 projects import `http` and `HttpResponse` from `msw`.
- Add a realistic delay (200–500 ms) so that loading states are visible in the demo.
- `json-server` 1.x is a beta with different flags from 0.17 (`--delay` is gone). Pin the version that you use.
