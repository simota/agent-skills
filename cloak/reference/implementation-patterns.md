# Privacy Implementation Patterns

Contracts for the code Cloak emits. Write the code in the target project's own stack and idiom.

## Consent Management

- One toggle per purpose: `necessary` (always true, not toggleable), `analytics`, `marketing`, `personalization`, `thirdPartySharing`.
- `ConsentRecord` stores `userId`, preferences, **policy version**, `collectedAt`, collection method (`banner | settings | signup`), and proof of consent (GDPR Art. 7).
- Gate every processing step on the purpose it serves. With no verified consent context, the backend defaults to `necessary` only.
- When consent is missing, skip silently: no error, and no log of the skipped event.
- Load analytics SDKs and marketing pixels only **after** consent. Never load first and suppress later.

## PII Redaction

- Redact log messages **and** structured metadata before transport. Value patterns → `pii-detection.md`.
- API responses expose a PII level by caller authorization: `full` (internal admin only), `partial` (masked email, no phone or address), `anonymous` (keyed-hash ID and non-identifying fields only).
- Error responses carry a code, a safe message, and a request ID. Internal context is logged server-side, redacted. Unknown errors never expose internals.

## DSAR Handler

- Request types: `access | deletion | rectification | portability | restriction`. The deadline runs from verification: 30 days (GDPR) or 45 days (CCPA).
- **Access**: collect from every service, export machine-readable, then write an audit entry with a hashed subject ID and category names only.
- **Deletion** order:
  1. Check legal holds and retention obligations; stop with `LEGAL_HOLD` if any apply.
  2. Cascade across services. Delete where permitted; anonymize records that accounting law keeps; schedule redaction for backups.
  3. Notify processors (GDPR Art. 17(2)).
  4. Record per-service results. A failed service is reported as failed, never dropped from the audit entry.

## Data Retention Defaults

| Category | TTL | Action |
|----------|-----|--------|
| Session logs | 90 days | delete |
| Analytics events | 1 year | anonymize |
| User accounts | 30 days after deletion request | delete |
| Financial records | 7 years (legal) | anonymize |

Enforce with a scheduled job that writes category, record count, and action to the audit log.

## De-identification

Technique, parameters, and key custody → `pseudonymization-techniques.md`. A reversible or unsalted-hash output is pseudonymized, not anonymized; do not name it `anonymized_*` in a schema or view.

## Schema Privacy Annotations

Annotate every PII column with tier, lawful basis, and retention:

```sql
-- PII:Personal, Basis:Contract, Retention:account_lifetime+30d
email VARCHAR(255) NOT NULL,
-- PII:Sensitive, Basis:Consent, Retention:until_revoked
phone VARCHAR(20),
```

Keep `consent_version`, `consent_given_at`, and `deleted_at` on the subject table, with a partial index on `deleted_at` for retention jobs.

## Data Flow Diagram Template (Mermaid)

```mermaid
graph LR
    subgraph Collection
        A[Web Form] -->|name, email| B[API Gateway]
        C[Mobile App] -->|location, device_id| B
    end

    subgraph Processing
        B -->|consent check| D{Consent Gate}
        D -->|analytics consent| E[Analytics Service]
        D -->|necessary| F[Core Service]
    end

    subgraph Storage
        F -->|encrypted| G[(Primary DB)]
        E -->|anonymized| H[(Analytics DB)]
    end

    subgraph Third Party
        E -.->|if consent| I[Analytics Provider]
        F -.->|DSAR export| J[Data Subject]
    end

    subgraph Deletion
        K[Retention Cron] -->|TTL expired| G
        K -->|TTL expired| H
        L[DSAR Handler] -->|deletion request| G
        L -->|deletion request| H
    end

    style D fill:#ff9,stroke:#333
    style G fill:#f96,stroke:#333
    style H fill:#9f9,stroke:#333
```

## Per-Recipe Behavior (SKILL.md excerpt)

Behavior notes per Recipe:
- `pii`: Full-codebase PII scan and classification. Focus on DISCOVER → CLASSIFY phases. Recall ≥95% is mandatory.
- `flow`: Full data flow visualization: collection → processing → storage → sharing → deletion. Focus on the MAP phase.
- `consent`: Implement consent-capture patterns, preference center, and granular opt-in/opt-out.
- `dpia`: EU AI Act FRIA + GDPR DPIA dual assessment. Risk scoring and mitigation measures.
- `gdpr`: GDPR/CCPA/APPI compliance code patterns implementation. Includes DSAR handlers and retention enforcement.
- `ccpa`: California-specific implementation. Consumer rights (know/delete/correct/opt-out of sale-or-share/limit-SPI), GPC honoring with visible confirmation, service-provider/contractor/third-party contractual flow-down, 2026 ADMT and risk-assessment readiness.
- `appi`: Japan-specific implementation. Three-tier taxonomy (personal information (個人情報) / pseudonymously processed information (仮名加工情報) / anonymously processed information (匿名加工情報)), Article 28 cross-border transfer, Article 27(2) opt-out filing, special care-required personal information (要配慮個人情報) explicit consent, PPC notification (preliminary report within 3-5 days).
- `pseudonymize`: Technique selection for de-identification — k-anonymity / l-diversity / t-closeness / differential privacy parameter calibration, tokenization vs HMAC vs format-preserving encryption tradeoffs, key custody and destruction protocol distinguishing pseudonymization from anonymization.
- `mobile`: Mobile-specific privacy review. Validate `PrivacyInfo.xcprivacy` (host app) + every third-party SDK's independent manifest (reject if any missing — Apple ITMS-91056/91061/91065 path). Audit Google Play Data Safety form against actual runtime collection including SDK side-effects (`Settings.Secure.ANDROID_ID`, ad SDK collection, analytics initialization); Google ML-monitors discrepancies. Design 5.1.2(i) third-party AI consent UI: provider-named (e.g., "Share your message with OpenAI?"), in-app explicit consent, per-provider ledger, on-device fallback path (Foundation Models / Gemini Nano), revocation surface. Confirm EAA / EN 301 549 / WCAG 2.1 AA conformance for EU-distributed apps (effective 2025-06-28, EAA-mandated for EC / banking / transit booking / messaging since then; existing services have until 2028-06-28). Hand off implementation to `Native`; legal-text wording to `Canon`.
