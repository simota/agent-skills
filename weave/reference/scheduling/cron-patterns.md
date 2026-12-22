# Cron Patterns — Authoring, Validation, Platform Differences

Complete reference for cron expression design, validation, and platform-specific behavior. Read when authoring or reviewing any cron expression.

> **Is cron the right tool?** Treat cron as the right answer when the job is **stateless, idempotent, and fits comfortably in one execution window** — `nightly ETL trigger`, `cache pre-warm`, `cert-renewal poll`. Reach for a durable workflow scheduler (Temporal Schedules, Inngest, Azure Durable Functions) when the work is long-running, must survive worker crashes, needs catch-up after operator pause, or needs first-class "wait hours / days for an external signal" semantics. Kubernetes CronJob remains the cheap default for stateless containerised jobs; Temporal Schedules become the cheaper choice once the job grows retry / pause / time-machine requirements that you would otherwise reimplement on top of cron.

---

## Field Formats: 5-field vs 6-field

| Format | Platforms | Trap |
|---|---|---|
| 5-field Unix | crontab, K8s CronJob, GitHub Actions, Cloud Scheduler, sidekiq-cron, BullMQ, Celery | A sixth field fails validation |
| 6-field Quartz / Spring | Quartz, Spring `@Scheduled` | Leading seconds field; Quartz requires `?` in day-of-month or day-of-week |
| 6-field EventBridge | AWS | Trailing year field; `?` required in day-of-month or day-of-week |

Sunday is 0 or 7 in Unix cron but 1 in Quartz; use `SUN` in Quartz. Prefer explicit expressions over `@daily`-style aliases, which GitHub Actions rejects. `L` (last day of month) works in Quartz and EventBridge, not in Unix cron.

---

## Anti-patterns

| Anti-pattern | Symptom | Fix |
|--------------|---------|-----|
| Interval shorter than p99 runtime | Overlapping runs, duplicated side effects | Distributed lock, longer interval, or platform overlap policy (`concurrencyPolicy: Forbid`, `@DisallowConcurrentExecution`) |
| Local wall-clock time inside a DST transition (01:00-03:00 in US/EU, midnight in `America/Santiago`) | Skipped in spring, run twice in autumn | Run in UTC, or state an explicit DST policy |
| `0 0 31 * *` | Fires only in 31-day months (7 times/year) | `L` where supported, otherwise daily run + is-last-day check |
| `0 0 15 * 1` | Vixie cron fires on the 15th OR any Monday; Quartz and EventBridge reject it | Pick one filter; express the other at application level |
| GHA schedule for tight SLA | Minimum interval 5 min; delays under load | EventBridge Scheduler or Cloud Scheduler |

---

## Platform Traps

- **GitHub Actions**: UTC unless `timezone:` (IANA) is set next to `cron`; a time inside the spring-forward gap runs at the next valid time. Best-effort delivery, default branch only, disabled after 60 days without activity in public repos. [Source: [schedule event](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)]
- **AWS**: classic EventBridge Rules are UTC only; EventBridge Scheduler supports `ScheduleExpressionTimezone`, one-time `at(...)`, flexible windows, and a per-schedule retry policy.
- **Kubernetes**: always set `spec.timeZone` (stable since 1.27), `concurrencyPolicy`, and `startingDeadlineSeconds` (`> 10`).
- **Sidekiq**: 25 retries by default, then the dead set for 6 months.
- **BullMQ**: use `upsertJobScheduler`; the `repeat` API is deprecated since v5.16.0. [Source: [Job Schedulers](https://docs.bullmq.io/guide/job-schedulers)]
- **Celery**: no built-in DLQ.
- **Temporal**: use Schedules for new work; the workflow ID is the idempotency key.

---

## Checklist: before shipping a cron expression

- [ ] Field count matches the platform (5 vs 6).
- [ ] Timezone annotated (IANA name) in the spec AND in the platform config.
- [ ] DST policy explicit if the schedule runs at local wall-clock.
- [ ] Next-fire simulated across at least one DST boundary.
- [ ] Next-fire simulated across a month boundary, including short months if `day-of-month` used.
- [ ] Overlap policy declared (platform config + app-level lock if needed).
- [ ] dom/dow combination semantics verified for the platform.
- [ ] Next-fire times computed with a library for that dialect, not by eye.
- [ ] Paired with retry policy.
- [ ] Paired with idempotency key.

---

## Platform Implementation Matrix

| Platform | Cron format | Timezone | Retry | DLQ | Idempotency |
|----------|------------|----------|-------|-----|-------------|
| **GitHub Actions** | 5-field Unix | UTC default, IANA via `timezone:` | Manual in workflow | None native — log + issue | Manual |
| **AWS EventBridge** | 6-field `cron(...)` | UTC or local via rule | Lambda retry (2 default) + async DLQ | SQS DLQ | Request-ID based |
| **K8s CronJob** | 5-field Unix | UTC (cluster) or spec.timeZone (stable since v1.27; embedded Go tzdata fallback) | `backoffLimit` | Failed-job history + external | Manual |
| **Cloud Scheduler** (GCP) | 5-field Unix + `timeZone` | Any IANA | Retry config on Job | Pub/Sub DLQ | Manual |
| **Sidekiq** (Ruby) | cron-parser via sidekiq-cron | Any IANA | Built-in exp backoff (25 retries) | Morgue queue | `sidekiq_options lock: :until_executed` |
| **BullMQ** (Node) | Job Schedulers API (v5.16+; `repeat` deprecated) | Any IANA | `attempts` + `backoff: exponential` | `failed` list | Custom via job ID |
| **Celery Beat** (Python) | crontab() | Any IANA | `autoretry_for`, `retry_backoff` | Result backend + manual | `task_ignore_result`, custom |
| **Temporal** | Built-in cron + workflow | Any IANA | `RetryPolicy` with backoff/coefficient/max | `CancelChildWorkflow` / Queues | Workflow ID = idempotency key |

---

## Signal Keywords -> Recipe (full table)

For natural-language input without an explicit subcommand. Subcommand match wins if both apply. Recipes are Weave's own (`weave/SKILL.md` § Recipes, the canonical table); temporal sub-topics without a dedicated Recipe route to `schedule`.

| Keywords | Recipe |
|----------|--------|
| `cron`, `schedule`, `recurring`, `periodic` | `schedule` |
| `timezone`, `TZ`, `DST`, `UTC`, `daylight saving` | `schedule` |
| `retry`, `backoff`, `DLQ`, `dead letter`, `rate limit`, `throttle`, `token bucket`, `leaky bucket`, `GCRA` | `retry` |
| `backfill`, `catchup`, `replay`, `reprocess` | `schedule` (catchup vs skip-forward with an explicit watermark) |
| `holiday`, `business day`, `fiscal year`, `営業日`, `祝日` | `schedule` (with `reference/scheduling/business-calendar.md`) |
| `deadline`, `context deadline`, `timeout budget`, `AbortSignal deadline`, `grpc-timeout` | `timeout` |
| `window`, `tumbling`, `sliding`, `session window`, `watermark`, `late arrival` | `schedule` |
| `idempotent`, `idempotency key`, `dedup`, `exactly-once`, `effectively-once`, `Stripe-Idempotency` | `retry` (idempotency contract) |
| `GitHub Actions cron`, `GHA schedule` | `schedule` (apply timezone + best-effort caveat; `.github/workflows/*.yml` snippet) |
| `EventBridge`, `AWS scheduled rule` | `schedule` (6-field + SQS/DLQ plan via `retry`) |
| `K8s CronJob`, `Kubernetes scheduled` | `schedule` (manifest with `concurrencyPolicy` + `startingDeadlineSeconds`) |
| unclear temporal request | `schedule` (full `CAPTURE → MODEL → VALIDATE → REFINE → HANDOFF` workflow; schedule contract with all six fields) |
