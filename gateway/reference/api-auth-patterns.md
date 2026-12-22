# API Auth Patterns Reference

Purpose: Choose and design the API authentication contract. Cover OAuth 2.1 (with PKCE), OpenID Connect (OIDC), JWT bearer, mTLS, and API keys. Define scope taxonomy, audience claims, token lifetime, refresh strategy, and IdP integration.

> Design floor: **RFC 9700 / BCP 240** (OAuth 2.0 Security BCP) plus the OAuth 2.1 draft — PKCE for all clients, exact `redirect_uri` match, no Implicit or Password grant. OAuth 2.1 is still an [Internet-Draft](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/); cite RFC 9700 where a published standard is required. Passkeys / WebAuthn are the default user-facing factor. MCP / agent endpoints publish Authorization Server Metadata (RFC 8414), which OpenAPI 3.2 references through `oauth2MetadataUrl`.

## Scope Boundary

- **gateway `auth`**: API auth contract design (this document).
- **Builder (elsewhere)**: Verification middleware implementation.
- **Crypt (elsewhere)**: Key management depth (KMS, rotation, HSM).
- **Sentinel (elsewhere)**: Static security analysis of auth code.
- **Probe (elsewhere)**: Runtime testing of auth flows.
- **Cloak (elsewhere)**: Token-level PII / consent rules.

## Choosing the Right Auth

| Scenario | Choose | Notes |
|----------|--------|-------|
| 1st-party SPA | OAuth 2.1 + PKCE + httpOnly cookie | No client secret in browser |
| 1st-party mobile | OAuth 2.1 + PKCE + system browser | App-Auth pattern |
| 1st-party server-side web | OAuth 2.1 Authorization Code + client secret | Standard confidential client |
| B2B service-to-service | OAuth 2.1 Client Credentials | Optionally JWT bearer with assertion |
| Partner / 3rd-party developer | OAuth 2.1 + scopes per app | Like Stripe / GitHub |
| Internal platform | mTLS or signed JWT | High trust, fixed clients |
| Public read-only | API key + scope | Low value, easy onboarding |
| Federated identity (SSO) | OIDC over OAuth 2.1 | id_token + userinfo |
| Webhook callback signing | HMAC-SHA256 | Not auth per se; provider-side |

## Token Shapes

JWT default for distributed systems; opaque for high-assurance (banking), where instant revocation outweighs an introspection round-trip.

### JWT claims

Required: `iss`, `sub`, `aud`, `exp`, `iat`, `jti`, `scope`. Custom when needed: `tenant_id`, `roles`.

Validate `aud` always. Audience-confused tokens are a classic vulnerability.

### Token lifetime

| Token | Typical TTL |
|-------|-------------|
| Access token | 5-60 min (15 min default) |
| ID token (OIDC) | 5-60 min |
| Refresh token | 7-90 days, rotated on use |
| API key | indefinite (rotate manually) |
| Service-to-service token | minutes; renewed via client credentials |

Long-lived bearer tokens are a foot-gun. Use refresh + short access tokens.

## Scope Taxonomy

Design scopes per *resource* + *action*:

```
read:invoices
write:invoices
delete:invoices
admin:invoices
```

Or hierarchical:

```
billing.read
billing.write
billing.admin
```

Anti-patterns:
- One mega-scope (`api`) — no granularity.
- Scope per endpoint — too fine, unmanageable.
- Conflating role and scope — scope is *capability*, role is *who*.

## API Key

Simple but inflexible. Best practices:
- Treat as bearer secret (use Authorization header, not URL).
- Per-environment + per-app scoping.
- Hash at rest (don't store plaintext).
- Reveal once at creation; let users rotate.
- Display last 4 chars in UI for identification.
- Optional IP allowlist per key.
- Optional scope per key.

Never use API keys for end-user auth. They're for app-level access only.

## Defaults

- Signing: asymmetric (RS256 / ES256 / EdDSA), KMS / HSM in production, JWKS endpoint, 90-day rotation.
- mTLS cert rotation: 30-90 days; SPIFFE / SPIRE for workload identity.
- SPA uses a BFF with httpOnly cookies; mobile uses the AppAuth pattern; CLI uses device code.
- Refresh-token reuse revokes the whole token family.

## Output Template

```markdown
## API Auth Design: [API / Surface]

### Caller Inventory
| Caller type | Auth | Token type | TTL | Notes |
|-------------|------|-----------|-----|-------|
| SPA (1st party) | OAuth 2.1 + PKCE | JWT | 15m | BFF cookie |
| Mobile | OAuth 2.1 + PKCE | JWT | 15m | AppAuth |
| Service-to-service | Client Credentials | JWT | 5m | tenant-bound |
| Partner | OAuth 2.1 | JWT | 30m | per-app scopes |

### Token Specification
- **Algorithm**: [RS256 / ES256 / EdDSA]
- **JWKS**: [URL]
- **Required claims**: iss, sub, aud, exp, iat, jti, scope
- **Custom claims**: [tenant_id, roles, ...]
- **Audience**: [string; mandatory validation]

### Scope Taxonomy
| Scope | Capability |
|-------|-----------|
| read:X | ... |
| write:X | ... |
| admin:X | ... |

### Lifetime + Refresh
- Access: [TTL]
- Refresh: [TTL, rotation on use]
- Refresh family revocation on token reuse: yes

### Key Management
- Signing: [KMS / HSM]
- Rotation: [cadence]
- Old-key grace period: [days]

### IdP
- Provider: [Auth0 / Okta / Cognito / Keycloak / Authentik]
- SCIM provisioning: [yes/no]
- Federation: [SAML / Social / OIDC upstream]

### Error Semantics
- 401: missing/invalid token
- 403: token valid but lacks scope
- WWW-Authenticate: Bearer realm="api", error="..."

### Client Patterns
- SPA: BFF + httpOnly cookie
- Mobile: AppAuth
- CLI: device code

### Handoffs
- Builder: middleware impl
- Crypt: key mgmt
- Sentinel: static analysis
- Probe: runtime tests
- Vigil: detection rules
- Canon[regulatory]: regulated mapping
```

## Anti-Patterns

| Anti-pattern | Fix |
|--------------|-----|
| Long-lived JWT (1+ day) | Short TTL + refresh rotation |
| Skipping `aud` validation | Audience confusion attack |
| Symmetric HS256 in distributed system | Asymmetric (RS256/ES256/EdDSA) for verification at edge |
| Conflating role and scope | Scope = capability; role = identity attribute |

## Deliverable Contract

When `auth` completes, emit:

- **Caller inventory** with auth + token + TTL.
- **Token spec** (alg, JWKS, required + custom claims).
- **Scope taxonomy** per resource × action.
- **Lifetime + refresh policy** with rotation.
- **Key management** plan.
- **IdP choice** + provisioning + federation.
- **Error semantics** (401 vs 403, WWW-Authenticate).
- **Client patterns** per caller type.
- **Handoffs**: Builder, Crypt, Sentinel, Probe, Vigil, Canon[regulatory].
