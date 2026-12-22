# GraphQL Schema Design Reference

Purpose: Author a GraphQL SDL that is type-safe, performant under N+1 pressure, and evolvable across federated services. The contract is the schema and its operation limits — not the resolver code.

> Spec floor: the [September 2025 edition](https://spec.graphql.org/September2025/) (Schema Coordinates, `@oneOf` input objects). `@defer` / `@stream` are not in that edition; treat them as opt-in.

## Scope Boundary

- **Gateway `graphql`**: the SCHEMA/CONTRACT layer. Decides types, fields, nullability, Connection shape, complexity/depth limits, persisted-query policy, subscription transport, federation boundaries.
- **Builder `api`**: the IMPLEMENTATION layer. Writes resolvers, wires DataLoader, implements persisted-query storage, runs the WebSocket server. Receives the schema from Gateway via `GATEWAY_TO_BUILDER`.
- **Seek**: owns search retrieval architecture. If the schema exposes `search(query: String!): SearchConnection!`, Gateway `graphql` decides the Connection shape and nullability; Seek decides index, ranking, and vector fusion. Cross-link whenever a field returns search results.
- **vs Gateway `rest` / `openapi`**: mutually exclusive at the operation level. A single endpoint is either REST or GraphQL — do not mix in one contract. A product may expose both surfaces for different consumers.

If the question is "what does the schema look like?" → `graphql`. If it is "how do I implement the resolver?" → Builder `api`. If it is "how do I rank results inside `search`?" → Seek.

## Schema-First vs Code-First

| Approach | Pick when | Skip when |
|----------|-----------|-----------|
| Schema-first (SDL authored by hand, codegen for types) | Multiple languages consume the schema; design review is the bottleneck; federation is planned | Single-language team with fast iteration — SDL drifts from code |
| Code-first (types authored in TS/Python, SDL generated) | Single-language team, schema evolves with domain code | Cross-team contract review; SDL is the artifact humans review |

Default: **Schema-first** for public APIs and federated graphs. Code-first for internal monoliths.

## Type Design Principles

- Nullability is load-bearing — every `!` is a promise to never return null. Non-null a field only when the resolver truly cannot fail. Prefer null + error extension over partial schema collapse.
- Enums over free-form strings for bounded sets — enums are introspectable and codegen-friendly.
- `ID` scalar is opaque — do not assume UUID vs integer downstream.
- Input types are distinct from output types. Never reuse an object type as input.
- Use interfaces/unions for polymorphism (`SearchResult = Article | Product | User`). Clients can fragment on each.
- For exactly-one-of input shapes (e.g., `lookupBy: { id, email, phone }`), use the **`@oneOf`** input object pattern, not manual resolver checks.
- Refer to fields by **Schema Coordinates** (`User.email`, `Mutation.updateUser`, `User.email(format:)`) when emitting diffs, lint output, or registry annotations.

## N+1 Prevention — DataLoader

Wrap every cross-boundary fetch in a **request-scoped** `DataLoader` — never share a loader across requests (cache poisoning, user-data leaks across tenants).

Schema-side signals that Builder must add a loader:
- Any field that resolves from a different data source than its parent.
- Any list field whose items each have a nested object reference.

## Persisted Queries

Recommend static for public APIs, APQ for first-party web clients.

## Query Depth and Complexity Limits

Enforce both:
- **Depth limit**: reject queries with selection depth > N (typical: 10).
- **Complexity limit**: assign each field a cost (scalars = 1, list multiplier = `first` or default 10), reject queries whose summed cost > budget.

Complexity is superior to depth alone — depth does not penalize a wide query like `users(first: 1000) { posts(first: 1000) { comments(first: 1000) } }`.

## Schema Stitching vs Federation

| Approach | Pick when | Skip when |
|----------|-----------|-----------|
| Monolithic schema | Single team, single service, no cross-domain graph | Multi-team product |
| Schema stitching (gateway merges independent schemas by name) | Legacy or quick aggregation across two existing GraphQL services | New architecture — federation is strictly superior |
| Apollo Federation v2 (subgraphs declare ownership via `@key`/`@shareable`, explicit `@link` versioning required) | Multi-team, multi-service; each team owns a domain and its types | Single service — overhead without payoff |

Every subgraph SDL declares an explicit `@link(url: "https://specs.apollo.dev/federation/v2.x", ...)` version. The `@connect` / `@source` Connectors spec needs Federation 2.10 or later.

## Relay Spec — Connections, Cursors, Nodes

- Cursor-based, not offset-based (same reasoning as REST `rest` recipe).
- Global `Node` interface with opaque `id: ID!` enables `node(id: $id)` refetch pattern.
- Adopt Relay for any list field with > 100 expected items, even if the client is not Relay.

## Subscriptions

- Transport: **graphql-ws** over WebSocket for bi-directional, or **graphql-sse** for one-way streams and simpler infra.
- Scope each subscription tightly — `orderUpdated(orderId: ID!)` not `allOrderUpdates`. Broad subscriptions fan out to every connection and exhaust the server.
- Authenticate at connection init, not per message. Revoke on auth token expiry.
- Hand off the subscription transport and scaling story (sticky sessions or Redis pub/sub) to Builder `api`.

## Anti-Patterns

- `String` fields that encode JSON — defeats the type system.
- `Query.everything: [Everything!]!` — unbounded list with no pagination.
- Circular non-null references that force a 500 on any missing relation.
- Mutations that return `Boolean` — return the affected object so clients can update their cache in one round-trip.
- Sharing a DataLoader across requests.
- Launching federation without `@key` discipline — subgraph ownership collapses into chaos.
- Subscriptions without depth/complexity limits — a subscription runs every resolver on every event.

## Handoff

- **→ Builder `api`**: SDL path, DataLoader plan (which fields batch), persisted-query policy (APQ vs static), depth/complexity limits, subscription transport and auth model.
- **→ Seek**: if the schema has search fields, hand over the Connection shape and field-level filter arguments. Seek designs the retrieval; `graphql` keeps the schema shape.
- **→ `openapi`**: not applicable — GraphQL does not emit OpenAPI. For hybrid surfaces, author two separate contracts.
