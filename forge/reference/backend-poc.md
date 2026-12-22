# Forge Backend PoC Contract

> Purpose: keep prototype-only server behavior small and safe. Express, Fastify, and `ws` boilerplate is model-known.

## Shape

- One file, in-memory storage, one resource, and only the endpoints that the demo calls. Use the framework that the target repository already has; otherwise use Express or Fastify.
- Put storage behind a small `get / list / create / update / delete` interface. Builder can then replace it without a route rewrite.

## Guardrails

- Parse incoming WebSocket messages inside error handling; one malformed message must not stop the server.
