# Factory Patterns

**Purpose:** Radar's factory contract and library choice. Builder, trait, and sequence syntax is model-known.
**Read when:** Designing factory structures for a specific tech stack.

## Factory Contract

- One factory per entity, typed against the project's schema or model, with small explicit overrides.
- Resolve foreign keys in dependency order: independent entities first (User, Product) → one-level dependents (Order → User) → join/bridge tables last (OrderItem → Order + Product).
- Build the parent **once** and pass the same instance to every dependent field. Calling the parent factory separately for `user` and `userId` creates two different users.
- Name traits for test scenarios (`admin`, `deleted`, `unverified`) so non-default state is visible in the test.
- Generate unique values from sequences on a reserved domain (`user-1@test.example.com`); assert relations, not literal IDs.
- Separate build from persist; a factory never calls the DB directly.
- Fix the faker seed so a failure reproduces.
- The factory owns the data shape; MSW or another boundary stub owns the network surface. Feed MSW handlers from the same factories.
- Prefer code-based factories to JSON/YAML fixture files, which drift from the schema.

## Library Selection Guide

Use the library already in the repository. Otherwise:

| Language | Library | Best For |
|----------|---------|----------|
| TS/JS | Fishery + @faker-js/faker | TypeScript projects |
| Python | Polyfactory | FastAPI/Pydantic projects |
| Python | factory_boy | Django projects |
| Ruby | factory_bot | Rails projects |
| Go | gofakeit + functional options | Go projects |
| Rust | fake-rs | Rust projects |
| Java | Instancio | Java/Spring projects |
