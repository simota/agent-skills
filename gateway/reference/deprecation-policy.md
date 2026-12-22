# API Deprecation Policy Reference

Purpose: Design the contract for sunsetting parts of an API. Cover RFC 8594 (`Sunset` header), RFC 9745 (`Deprecation` header), deprecation timeline, client SDK migration, customer communication, and removal cutover.

## Scope Boundary

- **gateway `deprecation`**: Deprecation policy + signals (this document).
- **gateway `versioning` (elsewhere)**: URL/header versioning strategy.
- **gateway `breaking` (elsewhere)**: Breaking-change detection.
- **Launch (elsewhere)**: Actual rollout / cutover execution.
- **Voice (elsewhere)**: Customer-facing announcements.
- **Canon[regulatory] (elsewhere)**: Regulated APIs may have SLA-bound deprecation rules.

## Deprecation Lifecycle

```
ACTIVE  →  DEPRECATED  →  SUNSET (removal)
                         ↓
                     (response: 410 Gone or redirect)
```

| Stage | Signal | Operation |
|-------|--------|-----------|
| Active | none | Normal usage |
| Deprecated | `Deprecation: @<unix-ts>`, `Sunset: <date>`, `Link: <migration-url>; rel="deprecation"` | Still works; clients warned |
| Sunset | `Sunset` date passed; HTTP 410 Gone or 308 redirect | Removed |

## RFC 9745 — `Deprecation` Header

```
Deprecation: @1727136000           # Date (RFC 9651 Structured Field, Unix timestamp with @ sigil)
Deprecation: true                   # legacy boolean form (older drafts; many clients still recognize)
```

The value is a Structured Field Date (RFC 9651). Accept the legacy boolean form on the receive side; emit the Date form.

## RFC 8594 — `Sunset` Header

```
Sunset: Wed, 11 Nov 2026 23:59:59 GMT
```

HTTP-date format. Indicates when the resource will become unavailable.

## `Link` for Migration Docs

```
Link: <https://api.example.com/docs/migrate-v1-to-v2>; rel="deprecation"
Link: <https://api.example.com/v2/orders>; rel="successor-version"
```

Multiple `Link` headers are allowed. The endpoint still returns 200 with its data while deprecated; the signals are advisory.

## Timeline Standards

| Audience | Typical deprecation window |
|----------|----------------------------|
| Public API (3rd-party consumers) | 12+ months |
| Partner API (B2B integration) | 6-12 months |
| Internal API | 90 days minimum |
| Mobile app API | Span 2 store releases (~6 months) |
| Regulated context (banking) | Per SLA (often 24+ months) |

Shorter windows risk customer surprise + churn. Longer windows accumulate tech debt.

## Communication Cadence

| Time before sunset | Action |
|--------------------|--------|
| Day 0 (announcement) | Headers ON; blog post; email; changelog; in-app banner if applicable |
| Day -90 | Reminder email; SDK release with new endpoint; tutorial |
| Day -30 | Final reminder; in-product warning; reach top consumers directly |
| Day -7 | Brownouts (briefly return 503/429 with sunset hint, opt-out) |
| Day 0 (sunset) | Remove; respond 410 Gone with migration Link |
| Day +30 | Remove 410 stub; cleanup |

Brownouts (intentional, brief outages of the deprecated endpoint near sunset) force migrations of laggards while still allowing a graceful escape.

## What Triggers Deprecation?

| Reason | Approach |
|--------|----------|
| New, better version exists | Standard versioned deprecation |
| Security flaw in old shape | Faster timeline + clear comms |
| Cost / scale issue | Coordinate with Ledger; usually slower |
| Regulatory change | Canon[regulatory]; per-jurisdiction timing |
| Acquired/sunset feature | Customer outreach + custom support |

## Versioning Strategy Interplay

Deprecation maps to versioning style:

| Versioning | Deprecation method |
|-----------|---------------------|
| URL path (`/v1/...`) | Deprecate the prefix; routes are sunset together |
| Accept header (`application/vnd.api+json;version=1`) | Per-media-type sunset |
| Custom header (`X-API-Version: 1`) | Per-version-header sunset |
| Per-endpoint | Granular; per-route headers |
| Single rolling | Avoid; deprecation is about retiring something |

Hand off the version-strategy choice to the `versioning` recipe; this doc handles signaling once chosen.

## Output Template

```markdown
## Deprecation Plan: [API / Endpoint]

### Inventory
| Resource | Successor | Reason | Audience |
|----------|-----------|--------|----------|
| GET /v1/orders | GET /v2/orders | Schema improvements | Public |
| POST /v1/payment.refund | POST /v2/refunds | Verb-leaving for resource | Partner |
| ... | ... | ... | ... |

### Timeline
- **Announce date**: [YYYY-MM-DD]
- **Sunset date**: [YYYY-MM-DD] (window: [N months])
- **T-90 reminder**: [date]
- **T-30 reminder**: [date]
- **T-7 brownout**: [schedule]
- **T-0 cutover**: [date + time]
- **+30 cleanup**: [date]

### Signaling
On deprecated responses:
```
Deprecation: @[unix-ts]
Sunset: [HTTP-date]
Link: <[migration-url]>; rel="deprecation"
Link: <[successor-url]>; rel="successor-version"
```

After sunset:
```
HTTP/1.1 410 Gone
Link: <[successor-url]>; rel="successor-version"
Content-Type: application/problem+json

{ "type": "...", "title": "Endpoint sunset", "status": 410, ... }
```

### Communications
| Date | Channel | Audience | Owner |
|------|---------|----------|-------|
| Announce | Blog + email + changelog | All | DevRel + Voice |
| T-90 | Email + SDK release notes | Active callers | Voice |
| T-30 | Email + in-product banner | Top 100 callers | DevRel + CS |
| T-7 | Direct outreach to laggards | Top 10 callers | CS |

### Brownout Plan
- **Window**: [T-7 to T-1, daily 1-hour outage at 14:00 UTC]
- **Failure mode**: [503 + Sunset hint + Retry-After header]
- **Opt-out**: [VIP customers can request exemption via support]

### SDK Migration
- v1.x EOL: [date]
- v2.0 release: [date]
- Compatibility shim: [yes/no, duration]

### Monitoring
- Pre-sunset: 410-rate trend; alert if traffic stays > 1% at T-7
- Post-sunset: 410 traffic; identify stragglers; outreach

### Handoffs
- versioning: ensures URL strategy aligned
- Launch: cutover scheduling + flag
- Voice: customer-facing copy + email templates
- Canon[regulatory]: regulated context check
- Beacon: 410 / 503 dashboards
- Builder: SDK + compatibility shim
```

## Anti-Patterns

| Anti-pattern | Fix |
|--------------|-----|
| Removing endpoint without deprecation | Always announce + signal first |
| `Deprecation` header without `Sunset` | Pair them — clients need a date |
| Sunset window < 90 days for public API | 12+ months for public; less risks churn |
| No migration guide URL | Mandatory `Link: rel="deprecation"` |
| No brownout test | Stragglers don't migrate without pressure |
| Killing endpoints with 404 | Use 410 Gone; semantic "permanently removed" |
| No Retry-After on brownout 503 | Clients hammer; honor client retry semantics |
| Deprecation announced only in changelog | Email + blog + in-product + headers |
| Cutting off paying customers without outreach | T-30 direct contact for top 100 |
| Headers only on success responses | Include on 4xx too where applicable |
| No SDK compatibility shim | Forces synchronous migration; breaks staggered upgrades |
| Sunset date drift / silent extension | Erodes trust; commit publicly |

## Deliverable Contract

When `deprecation` completes, emit:

- **Inventory** with successor + reason + audience.
- **Timeline** with all milestone dates.
- **Signaling spec** (Deprecation, Sunset, Link headers).
- **Post-sunset response** (410 Gone with Link).
- **Communications plan** with channel + cadence.
- **Brownout plan**.
- **SDK migration plan**.
- **Monitoring plan**.
- **Handoffs**: versioning, Launch, Voice, Canon[regulatory], Beacon, Builder.
