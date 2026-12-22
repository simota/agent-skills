# Analytics Platform Integration

## Platform Selection

| Platform | Choose when | Governance or data trap |
|----------|-------------|-------------------------|
| **GA4** | Default web analytics; Google Ads linkage | Needs Consent Mode v2 signals for EEA/UK traffic; `ad_storage` is the single gate for Google Ads data since 2026-06-15, and Google Signals covers signed-in behavioral reporting only (`privacy-consent.md`) |
| **Amplitude** | Mature mid-market product analytics with strong cohort UX | Tracking-plan governance through Amplitude Data (former Iteratively) |
| **Mixpanel** | Mature event analytics; MCP Server for agent-driven queries | Event-based pricing since the 2025-02 rebuild; read current tiers from the pricing page |
| **PostHog** | One bundled stack (analytics, replay, flags, experiments, surveys) with an OSS option | — |
| **Contentsquare Product Analytics** | Experience + product analytics together | Contains the former **Heap**, acquired 2023-12-07 |
| **RudderStack** | Warehouse-native data ownership; tracking plan as code | — |
| **Snowplow** | Warehouse-native, self-describing events | **SLULA license since 2024-01-08**, not Apache 2.0; **OpenSnowcat** is the Apache 2.0 fork. Pre-2024 OSS Collector 3.x has known CVEs ([advisory](https://support.snowplow.io/hc/en-us/articles/26318139354909)) |
| **Statsig** | Existing Statsig users | OpenAI acquired it 2025-09-02; Amplitude took over the brand and customers in May 2026 while the original team stayed at OpenAI. Require an exit plan ([Amplitude](https://www.amplitude.com/blog/amplitude-and-statsig-partnership)) |
| **dbt Semantic Layer** | Single metric definition feeding several BI tools | Defines metrics, not events |

Default to PostHog for a single bundled stack, Amplitude or Mixpanel for mature product analytics, and RudderStack or Snowplow (after a license check) for warehouse ownership. Read prices and free tiers from the vendor page.

## Implementation Contract

- Wrap the vendor SDK in one module exposing `trackEvent`, `identifyUser`, and `trackPageView`; product code never imports the SDK directly.
- Gate every call on consent and strip PII first (`privacy-consent.md`).
- SPA page views: disable auto page-view capture and emit one event per route change.
- PostHog: set `person_profiles: 'identified_only'`.

## GA4 Limits

**GA4 hard limits (free tier)**:
- 500 distinct event names per property
- 25 parameters per event (incl. auto-collected → ~20-22 custom slots)
- 50 event-scoped custom dimensions + 50 custom metrics; 25 user-scoped dimensions
- Parameter name ≤ 40 chars, parameter value ≤ 100 chars (silently truncated)
- Event-level retention: **default 2 months, max 14 months** on free tier (must be manually extended); Large/XL properties force-capped at 2 months
- BigQuery export free-tier cap **~1M events/day**; explorations sample above 10M events
- Source: [GA4 configuration limits](https://support.google.com/analytics/answer/12229528?hl=en)

## Capability Detail (SKILL.md excerpt)

- semantic_metric_schema: Machine-readable KPI definition contract — every named metric (e.g. `active_user`, `activation_rate`, `retention`, `engagement`) MUST declare `formal_definition`, `event_source` (specific event names + identity source), `exclusion_rules` (internal_user / test_account / bot / deleted_account / preview_session), `bot_filter_method` (UA + behavior heuristic + IP allowlist), `dupe_detection` (idempotency key / dedup window / event-source hash), `polysemy_caveats` (legitimate cross-team variants per `lore.concept_consistency_audit` rule — e.g. Marketing-MAU vs Product-engaged-30d are recorded as parallel definitions, never forced into single canonical form). Anchors the Data Reality / Semantic Metrics Layer (Round 8 proposal intent) to existing pulse capability; consumes Insight Ledger `category: metric_definition` (v8 schema extension). v8 fold-in.
