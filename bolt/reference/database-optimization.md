# Bolt Database Query Optimization

Purpose: Bolt application-side query contract. Index types, ORM eager-loading syntax, and `EXPLAIN` node meanings are model-known.

## Ownership

Bolt fixes how the application issues queries: N+1, over-fetching, missing pagination, unbatched writes. Query-plan work, index selection, and safe `EXPLAIN ANALYZE` use belong to Tuner (`tuner/reference/explain-analyze-guide.md`); migrations belong to Schema.

## Checks Before Changing A Query

- Prove the N+1 from a query log or span count, and record the count before and after.
- Compare eager loading by JOIN with a second batched query. Joining several to-many relations multiplies rows.
- Select only the fields the caller uses.
- Batch writes in bounded chunks. A long transaction around a large batch holds locks.

## Rewrites That Change Results

A faster form is accepted only when it returns the same rows:

| Rewrite | Difference to check |
|---------|---------------------|
| `NOT IN (subquery)` to `NOT EXISTS` or anti-join | `NOT IN` returns no rows when the subquery yields a `NULL` |
| `OR` across columns to `UNION` | `UNION` removes duplicates; `UNION ALL` can return a row twice |
| Correlated count to `JOIN` + `GROUP BY` | Parents with zero children disappear under an inner join |
| `LIKE '%term%'` to full-text search | Full-text search matches lexemes, not substrings; a trigram index keeps substring semantics |

A sequential scan is not a defect by itself; judge it against table size and selectivity.
