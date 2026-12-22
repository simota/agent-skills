# Defensive Controls & False Positive Management

Purpose: Apply established defensive controls during `SECURE`, and manage false positives during `FILTER`. Covers headers, validation, secrets, rate limiting, confidence scoring, delta scanning, and SARIF output.

---

## 1. Security Headers

| Header | Purpose | Priority |
|--------|---------|----------|
| `Content-Security-Policy` | Prevent XSS and injection | Critical |
| `Strict-Transport-Security` | Force HTTPS | Critical |
| `X-Content-Type-Options` | Prevent MIME sniffing | High |
| `X-Frame-Options` | Prevent clickjacking | High |
| `Referrer-Policy` | Control referrer leakage | Medium |
| `Permissions-Policy` | Disable unnecessary browser features | Medium |

Note: `X-XSS-Protection` is deprecated in modern browsers; CSP is the replacement.

Baseline values: CSP `default-src 'self'`, no `'unsafe-inline'` or `'unsafe-eval'` in `script-src`, `frame-ancestors 'none'`, `base-uri 'self'`, `form-action 'self'`; HSTS `max-age=31536000; includeSubDomains`; `X-Content-Type-Options: nosniff`; `Referrer-Policy: strict-origin-when-cross-origin`; `Permissions-Policy` denying unused features. Ask before adding HSTS `preload`: removal from the preload list takes months.

### CSP Rollout

Start with `Content-Security-Policy-Report-Only` and a report endpoint, then switch to enforcing.

---

## 2. Input Validation

Boundary validation is mandatory. Prefer `Zod` when adding runtime schemas.

Validate `body`, `query`, and `params`; bound every string length; return path and message only, never the raw input. Reuse the repository's existing validation library when it has one.

---

## 3. Secret Management

Never hardcode secrets. Prefer environment variables with schema validation, then move to managed secret stores for production.

- Parse the environment through a schema at startup and fail on a missing value; JWT secrets are at least 32 characters.
- `.gitignore` covers `.env`, `.env.local`, `.env.*.local`, `*.pem`, `*.key`.

### Secret Stores (Production)

- **AWS Secrets Manager**: `GetSecretValueCommand` with region config
- **HashiCorp Vault**: `vault.read('secret/data/path')`
- **Rotation**: Use TTL-based cache (5min default) with lazy refresh

---

## 4. Rate Limiting

Use stricter limits on auth and expensive endpoints.

| Endpoint | Default |
|----------|---------|
| General | 100 requests per 15 min |
| Login | 5 failed attempts per 60 min (successful requests not counted) |

For distributed systems, use Redis-backed stores (`rate-limit-redis`).

---

## 5. False Positive Management

Raw SAST alerts contain ~53% false positives. Without filtering, teams stop trusting the tool.

| FP rate | Assessment | Developer trust |
|---------|------------|-----------------|
| `> 40%` | Harmful | Very low |
| `20-40%` | Needs work | Low |
| `10-20%` | Target range | Medium-High |
| `< 10%` | Excellent | High |

### Framework-Aware Suppression

Suppress findings when framework-native protections are in place:

```text
sanitizer_functions: [sanitizeHtml, escapeSQL, purifyInput]
auth_middleware: [requireAuth, requireRole, requireApiKey]
csrf_protection: "Next.js built-in CSRF protection"
rate_limiting: "Handled at API Gateway"
```

### Delta Scanning

| Mode | Scope | Use when |
|------|-------|----------|
| PR-level | Changed files only | Fast review and merge gates |
| Periodic | Full repository | Weekly or explicit full audits |
| Baseline | Existing findings suppressed | New scanner rollout on legacy code |

### Confidence Scoring

| Factor | Weight |
|--------|--------|
| Multi-engine consensus | `+30%` |
| Known pattern match | `+20%` |
| Data-flow reachability | `+25%` |
| Framework mismatch | `-20%` |
| Test or mock location | `-30%` |

Tiers: `HIGH (≥80%)` → include immediately · `MEDIUM (50-79%)` → report with note · `LOW (<50%)` → suppress unless exhaustive

### Hybrid LLM+SAST Filtering

| Approach | Accuracy |
|----------|----------|
| Rules only (SAST) | 35.7% |
| LLM only | 65.5% |
| LLM + SAST (Hybrid) | 89.5% |

LLM excels at: cross-function data-flow reasoning, upstream validation recognition, exploit-feasibility assessment, framework security guarantee recognition.

Semgrep Assistant Memories achieves 85% FP reduction by learning from past triage decisions. SAST-Genius (Semgrep + fine-tuned LLM) achieves 91% FP reduction.

---

## 6. SARIF Output

Use SARIF when CI, GitHub Code Scanning, or IDE tooling needs machine-readable results.

```json
{
  "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/main/sarif-2.1/schema/sarif-schema-2.1.0.json",
  "version": "2.1.0",
  "runs": [{
    "tool": { "driver": { "name": "Sentinel", "version": "1.0" } },
    "results": [{
      "ruleId": "SECRET-001",
      "level": "error",
      "message": { "text": "Hardcoded API key detected" },
      "locations": [{
        "physicalLocation": {
          "artifactLocation": { "uri": "src/config.ts" },
          "region": { "startLine": 42 }
        }
      }],
      "properties": { "confidence": 0.92, "owasp": "A07:2025" }
    }]
  }]
}
```

**Source:** [OWASP Top 10:2025](https://owasp.org/Top10/2025/) · [Semgrep Assistant Memories](https://semgrep.dev/blog/2025/why-ai-powered-memories-are-the-future-of-semgrep-sast/) · [SAST-Genius (arXiv)](https://arxiv.org/abs/2509.15433v2) · [InfoWorld: SAST + AI FP Reduction](https://www.infoworld.com/article/4093079/how-pairing-sast-with-ai-dramatically-reduces-false-positives-in-code-security.html)
