# Bolt Caching Strategy Patterns

Purpose: Bolt cache-layer selection and safety contract. Cache-aside, LRU, write-through, and HTTP header syntax are model-known.

## Layer Order

Try the cheapest layer first and stop at the first one that meets the target:

1. HTTP `Cache-Control` with `stale-while-revalidate` at the CDN or origin, for read-heavy endpoints.
2. In-process LRU, for a single instance.
3. Redis or another shared cache, when several instances must agree.

Caching masks a slow query; fix the query first (`PO-06` in `reference/optimization-anti-patterns.md`).

## Contract

- Every key has a TTL and a bounded keyspace.
- Hot keys carry a stampede guard: lock/lease or stale-while-revalidate. A background revalidation needs single-flight, or every stale read starts its own refresh.
- Invalidate by exact key or tag. Never run Redis `KEYS <pattern>` on a production path: it scans the whole keyspace and blocks the server. Use `SCAN` in maintenance code.
- Write-behind loses acknowledged writes if the process dies before the flush. Use it only when the data owner accepts that loss.
- User-specific or authorized responses use `private` or `no-store`, never a shared `s-maxage`.
- Include tenant, locale, and permission scope in the key whenever they change the value.
- State the accepted staleness window for each cached value.

## Framework and Provider Notes

- **LLM-backed features:** prompt caching comes before application caching. Hit-rate table: `oracle/reference/llm-application-patterns.md`; layout: `_common/PROMPT_CACHE_HIERARCHY.md`.
- **Next.js 16 Cache Components:** caching is opt-in per component. When migrating to `16+`, treat every previously cached fetch as uncached until it is annotated; see `shift/reference/framework-migration.md`.
