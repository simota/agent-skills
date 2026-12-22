# API Versioning Strategies

## Breaking vs Non-Breaking Changes

| Change | Breaking? |
|--------|-----------|
| Add optional field | No |
| Add new endpoint | No |
| New HTTP methods on existing endpoints | No |
| More permissive validation | No |
| Remove field | Yes |
| Rename field | Yes |
| Change field type | Yes |
| Add required field | Yes |
| Change URL structure | Yes |
| Stricter validation | Yes |
| Change authentication method | Yes |
| Change error response format | Yes |

## Strategy Selection

| Strategy | Best For | Caching | Client Complexity | Example |
|----------|----------|---------|-------------------|---------|
| URL Path (`/v1/`) | Public APIs, stable contracts | Excellent (path-based CDN) | Low | `/api/v2/users` |
| Date-Based (`2024-01-01`) | SaaS products, continuous delivery | Good | Medium | `Stripe-Version: 2024-06-20` |
| Header (`Accept-Version`) | Internal APIs, microservices | Moderate (Vary header needed) | Medium | `Accept-Version: 2` |
| Query Param (`?version=1`) | Testing, backwards compat tooling | Poor (cache busting risk) | Low | `/users?version=1` |
| Content Negotiation | Standards-based, hypermedia APIs | Moderate | High | `Accept: application/vnd.myapi.v2+json` |

**Recommendation:** URL path for public APIs; date-based for SaaS with rolling deployments.

### Date-Based Rules (Stripe model)

1. Each release date represents a stable API snapshot — clients that specify a date get that behavior forever.
2. New fields and backwards-compatible additions are transparent to all clients.
3. Breaking changes ship only in named releases; intermediate versions are additive-only.
4. Default version (no header) = latest — only safe for internal or test clients.
5. Store the client's pinned version server-side; return the version header in every response for auditability.

## Deprecation Signaling

For the full `Sunset` (RFC 8594) / `Deprecation` (RFC 9745) header contract, signaling rules, and timeline standards, see `reference/deprecation-policy.md` — the canonical source for deprecation signaling (`deprecation` recipe owns the SIGNAL/POLICY layer; `versioning` owns the URL/strategy layer).
