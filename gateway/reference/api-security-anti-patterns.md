# API Security Anti-Patterns

> Failure patterns in authentication/authorization, rate limiting, CORS, data exposure, and the OWASP API Security Top 10
> Scope: OWASP API Security Top 10 (2023) for API providers; OWASP Top 10 for Agentic Applications for APIs consumed by agents.

## 1. The 7 Major API Security Anti-Patterns

| # | Anti-Pattern | Problem | Symptoms | Countermeasure |
|---|-------------|------|------|------|
| **AS-01** | **API Key Only Auth** | Using an API key as the sole authentication mechanism | Key leakage grants full access; rotation is difficult | Combine with OAuth 2.0 + mTLS, enforce strict expiry/rotation, IP restrictions/device fingerprinting |
| **AS-02** | **Broken Object Level Authorization (BOLA)** | Manipulating object IDs grants access to other users' data | #1 on the OWASP API Top 10; BOLA accounts for 40% of all API attacks | Authorization checks on every DB operation, unguessable GUIDs, object-level authorization testing |
| **AS-03** | **Wildcard CORS** | `Access-Control-Allow-Origin: *` allows all origins | Authenticated requests accepted from any domain | Allowlist trusted domains, restrict methods/headers, control credentialed requests |
| **AS-04** | **No Rate Limiting** | No request-count limits, vulnerable to DoS/brute force | Sudden traffic spikes take down the whole service | Request quotas, per-IP limits, exponential backoff, abnormal-traffic alerting |
| **AS-05** | **Excessive Data Exposure** | Responses include unnecessary internal data/sensitive info | DB structure, internal logs, and personal data leak into responses | Return only the minimum necessary data, schema validation, data masking, response auditing |
| **AS-06** | **Inconsistent Auth Standards** | Different authentication methods per team/service | Ad-hoc workarounds, emerging security gaps | Unified cross-service authentication/authorization standard, defined minimum security requirements |
| **AS-07** | **Poor Logging and Monitoring** | Auth attempts and anomalous access are not logged | Untraceable after an incident, no post-hoc analysis possible | Log auth attempts/excessive requests/anomalous patterns, integrate with an observability system |

---

## 2. Collaboration with Gateway

```
Usage within Gateway:
  1. SURVEY phase: security screening against AS-01 through AS-07
  2. PLAN phase: cross-check against the OWASP API Top 10
  3. VERIFY phase: confirm authentication/authorization/CORS configuration
  4. PRESENT phase: security improvement report

Quality gates:
  - API-key-only auth → propose OAuth 2.0 + PKCE (prevents AS-01)
  - Direct ID reference with no authorization check → detect BOLA, propose fix (prevents AS-02)
  - CORS `*` setting → propose trusted-domain allowlist (prevents AS-03)
  - Rate limiting not configured → propose 429 + Retry-After implementation (prevents AS-04)
  - Unnecessary fields in responses → design minimal data return (prevents AS-05)
  - Old API versions left running → deprecation + removal plan (prevents OWASP API9)
  - securitySchemes undefined in OpenAPI → add security definitions (prevents misconfiguration)
```
