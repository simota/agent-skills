# Parallel Browser Sessions

Reference for Vector's `parallel` recipe. Covers `BrowserContext` isolation, worker pool sizing, shared auth state, per-task timeouts, queue management for batches >100 URLs, and throughput vs detection trade-off.

---

## 1. When Parallelism Is Justified

| Scenario | Parallelism? | Reason |
|---|---|---|
| Single page interaction | No | Serialization adds nothing |
| Scraping 5-10 URLs | Maybe | Per-request overhead may dominate |
| Scraping 100-1000 URLs | Yes | Throughput matters; concurrency 3-8 |
| 10K+ URLs | Yes + queue | Backpressure + checkpointing required |
| Logged-in flows across N accounts | Yes | One context per account, isolation mandatory |
| A/B test variants | Yes | One context per variant for clean state |
| Cross-browser validation | Yes | One context per engine (chromium/webkit/firefox) |

**Anti-pattern**: opening N pages in one context for "parallelism" — they share cookies/cache/IndexedDB and serialize on the same JS event loop for blocking operations. **One context per worker** is the only reliable isolation.

---

## 2. Worker Pool Sizing

### Constraints
- **CPU cores** — each Chromium instance ≈ 200-500MB RAM, ~1 core under load
- **Target rate limit** — N workers × M req/sec ≤ allowed rate
- **Detection threshold** — too many concurrent IPs from one source increases bot signal
- **Network bandwidth** — typically not the limit for HTML scraping
- **Anti-bot system tolerance** — Cloudflare/Akamai allow N concurrent connections per source IP

### Default sizing
```
pool_size = min(
  CPU_cores / 2,                           # leave headroom
  target_rate_limit / per_worker_rate,     # rate budget
  detection_safe_concurrency,              # typ. 3-8 per source IP
)
```

### Common starting points
- Local dev: 3-4 workers
- CI runner (4 cores): 2-3 workers
- Dedicated scraping VM (16 cores): 6-10 workers
- With residential proxy rotation: up to 20-30 (each gets unique IP)

---

## 3. BrowserContext Isolation

One `BrowserContext` per worker isolates cookies, storage, cache, service workers, auth, and permissions. Contexts in one `Browser` still share the browser and GPU processes; launch a separate `Browser` per worker when one crash must not take the others down. Close every context in a `finally` block.

---

## 4. Shared Auth State (Write-Once Read-Many)

Authenticate once in a setup step, save `storageState`, and give every worker a read-only copy.

- `auth.json` contains session tokens — treat as secret, gitignore, encrypt at rest
- Sessions expire — refresh logic required for long-running pools
- Avoid simultaneous mutations (e.g., 5 workers POST'ing the same form) → server-side dedup or worker-level locking needed
- For multi-account pools: one `auth-{accountId}.json` per identity; never share

---

## 5. Pool Implementation Patterns

| Batch | Mechanism |
|---|---|
| < 100 | `Promise.all` |
| < 1K | `p-limit` |
| 1K-10K | `p-queue` with `intervalCap` for the rate limit |
| 10K+ | BullMQ + Redis (durable, multi-machine) |

A persistent context per worker is 3-5x faster than one per task. Use it only when pages cannot pollute each other, and clear cookies between tasks when they can.

---

## 6. Per-Task Timeout & Cancellation

- Navigation: 30s default
- Element wait: 10s default
- Whole task budget: 60-120s (covers nav + extract + recovery)
- Worker max lifetime: 1-2 hours (recycle to avoid memory leaks)

---

## 7. Queue Management for Large Batches

- Backpressure: cap concurrency and requests per interval together.
- Checkpoint every result to append-only `.vector/checkpoint.jsonl`; on restart, skip completed URLs. Use one file per process.
- End with an aggregate failure report grouped by error message.

---

## 8. Throughput vs Detection Trade-Off

| Concurrency | Throughput | Detection risk |
|---|---|---|
| 1 (serial) | Lowest | Lowest — looks like one user |
| 3-5 | Good | Low — single power user |
| 10-15 | High | Moderate — small office |
| 30+ | Very high | High — bot pool signature |
| 100+ | Maximum | Almost certain detection without proxy rotation |

### Mitigation when scaling up
- Distribute across residential IPs (one IP per worker minimum)
- Stagger starts (don't fire 50 workers in same second)
- Add jitter between requests
- Honor `Retry-After` headers
- Backoff on 429/503 (exponential + jitter)

---

## 9. Decision Walkthrough Template

```
Total URL count: ____
Per-URL avg time: ___s
Target throughput: ___ URLs/min
Detected anti-bot: Yes / No (system: ____)

Pool sizing:
  CPU cores: ___
  RAM available: ___ GB
  Per-worker estimate: 300-500 MB
  Calculated pool size: ___
  Rate-limit budget: ___ req/min

Auth strategy:
  □ No auth required
  □ Single shared auth (storageState)
  □ Per-account auth (one context per identity)

Queue strategy:
  □ Promise.all (small batches < 100)
  □ p-limit (medium batches < 1K)
  □ p-queue with rate cap (1K-10K)
  □ BullMQ + Redis (10K+, persistent, multi-machine)

Resilience:
  □ Per-task timeout (default 120s)
  □ Checkpoint to JSONL (every N tasks or every result)
  □ Worker max lifetime (recycle every 1-2h)
  □ Aggregate failure report at end
  □ Retry transient failures (network, 5xx) with backoff

Detection mitigation:
  □ Jittered delays
  □ UA rotation
  □ Proxy rotation (one IP per worker for >10 concurrency)
  □ Honor Retry-After / 429
```
