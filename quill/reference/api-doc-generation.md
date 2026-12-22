# API Documentation Generation

Purpose: Read this when Quill must document or generate API reference material for TypeScript libraries, REST APIs, or GraphQL schemas.

## TypeDoc (TypeScript)

- 0.28+ needs TypeScript 5.0 or later and is ESM-only; CommonJS plugins must be migrated or wrapped with dynamic `import()`.
- Exclude tests, private, and protected members; publish the version in the output.

| Tag | Purpose |
|-----|---------|
| `@expand` | Inline the type's members wherever it is referenced (good for React prop interfaces) |
| `@inline` | Resolve type alias at the point of use |
| `@preventExpand` / `@preventInline` | Override inherited expansion on a per-symbol basis |
| `@disableGroups` | Disable grouping for a given reflection; use `@group none` / `@category none` to suppress headings |

- `basePath` affects both relative link resolution and rendered source paths.
- `displayBasePath` changes the rendered base path for sources only.

Source: [TypeDoc Changelog](https://typedoc.org/documents/Changelog.html) · [TypeDoc Tags](https://typedoc.org/documents/Tags.html)

## REST (OpenAPI Annotations)

- If the project already generates OpenAPI from code or keeps a spec file, extend that source. Do not add `swagger-jsdoc` beside it.
- Annotate every status code that the handler returns, including error bodies, and reuse `components/schemas` references.
- Match the `openapi` version that the project's tools use. Contract design and breaking-change review belong to Gateway.
- Validate the generated document in CI; never generate docs from runtime traffic without schema validation.

## GraphQL

Write descriptions in the schema (`"""..."""`), not in resolvers. State the constraints that the type cannot express: length, uniqueness, authorization precondition, and nullability reason.
