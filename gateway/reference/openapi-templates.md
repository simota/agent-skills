# OpenAPI Templates

> Default to [OpenAPI 3.2](https://spec.openapis.org/oas/v3.2.0.html) for new APIs; emit 3.1 when the consumer's tooling requires it.

| 3.2 capability | What it unlocks |
|----------------|-----------------|
| `itemSchema` on `text/event-stream`, `application/jsonl`, `application/json-seq`, `multipart/mixed` | First-class streaming contracts (SSE / JSON Lines / multipart feeds) without prose disclaimers |
| `query` operation + `additionalOperations` | Native HTTP `QUERY` method (RFC 10008) plus a defined slot for non-standard methods |
| `querystring` | Whole query string as a Schema Object — clean validation when arbitrary query keys are not enumerable |
| Hierarchical Tags (`summary`, `parent`, `kind`) | Real taxonomy; tooling can filter sections deterministically |
| OAuth 2.0 Device Code + `oauth2MetadataUrl` | Smart-TV / CLI / kiosk flows + automatic discovery of OAuth 2.0 AS metadata (RFC 8414) |
| Improved `multipart/form-data` per-part schema | Mixed file + JSON upload contracts without ad hoc encoding rules |

## Error Response (RFC 9457 Problem Details)

```yaml
ErrorResponse:
  type: object
  properties:
    type: { type: string, format: uri }
    title: { type: string }
    status: { type: integer }
    detail: { type: string }
    instance: { type: string, format: uri }
```

---

## Document Rules

- `info` carries title, version, contact, and license; every operation carries `tags`, `summary`, `operationId`, and its full status set.
- Pagination, error, and security definitions live in `components` and are referenced, never inlined.
- IDs in examples use typed prefixes (`usr_123abc`). `limit` defaults to 10 with a maximum of 100.

## Migration Checklist: 3.0 → 3.1+

- [ ] Replace all `nullable: true` with `type: ["T", "null"]`
- [ ] Convert boolean `exclusiveMinimum`/`exclusiveMaximum` to numeric form
- [ ] Move webhook definitions to top-level `webhooks` block
- [ ] Audit `$ref` siblings — they now take effect (may change validation behavior)
- [ ] Update validators and code generators to JSON Schema 2020-12 compatible versions
