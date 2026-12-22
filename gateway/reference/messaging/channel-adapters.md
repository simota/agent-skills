# Channel Adapter Patterns

## Adapter Contract

- One adapter per platform behind a shared interface: lifecycle (`initialize`, `shutdown`, `healthCheck`), inbound `normalizeMessage` / `normalizeEvent`, outbound `adaptMessage` / `send`, and `supports(feature)`.
- `PlatformType`: `slack | discord | telegram | whatsapp | line | teams`.
- `PlatformFeature`: `threads | reactions | rich_embeds | buttons | file_upload | voice | video | ephemeral | scheduled_messages | message_editing | message_deletion`.
- `UnifiedMessage` is a discriminated union on `type`: `text | rich | interactive | file | system`. Every variant carries `id`, `timestamp`, `channelId`, `userId`, `platform`, optional `threadId`, `metadata`. `rich` requires `fallbackText`; `interactive` requires `callbackId`.
- The router fans out with `Promise.allSettled` and returns one result per `platform:channelId`; a missing adapter is a per-target failure, not an exception.

## SDK Selection

| Platform | Default | Constraint |
|----------|---------|------------|
| Slack | Bolt (`@slack/bolt`); `@slack/web-api` for low-level control | RTM API is legacy: use Events API or Socket Mode |
| Discord | `discord.js`, API v10 | Large dependency |
| Telegram | `grammy` | — |
| WhatsApp | Cloud API | Baileys has fuller access but is unofficial and reverse-engineered: breakage risk |
| LINE | `@line/bot-sdk` | — |
| Teams | Teams SDK; Microsoft 365 Agents SDK when the agent also runs outside Teams | Bot Framework SDK (`botbuilder`) is archived and unsupported since 2025-12-31 ([migration](https://learn.microsoft.com/en-us/microsoft-365/agents-sdk/bf-migration-guidance)); new multi-tenant bot registrations are closed |

## Platform Feature Matrix

| Feature | Slack | Discord | Telegram | WhatsApp | LINE | Teams |
|---------|-------|---------|----------|----------|------|-------|
| Text messages | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Rich formatting | Blocks (Block Kit) | Embeds + Components V2 | HTML/MD | Limited | Flex Message | Adaptive Cards |
| Buttons/Actions | ✅ | ✅ Components V2 | Inline KB | Buttons | Quick Reply | ✅ |
| Threads | ✅ | ✅ | Reply-to | ✅ | ❌ | ✅ |
| Reactions | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| File uploads | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Ephemeral msgs | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Slash commands | ✅ | ✅ | Bot commands | ❌ | ❌ | Commands |
| Message editing | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| Webhooks inbound | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| WebSocket | ✅ (Socket Mode) | ✅ (Gateway v10) | ❌ (polling) | ❌ | ❌ | ❌ |
| AI/LLM agent support | ✅ (Bolt) | ❌ native | ❌ | ❌ | ❌ | ✅ (Copilot) |
| Rate limits | Tier-based (non-Marketplace restricted) | 50 req/s global + per-route X-RateLimit-Bucket | 30 msg/sec | Varies | 100k/min | Varies |

> **Discord Components V2:** Use `IS_COMPONENTS_V2` message flag (`1 << 15`) to enable Section, Container, Separator, Text Display components. Up to 40 components per message. When flag is set, `content` and `embeds` fields are disabled. Recommended for all new Discord apps. Source: [docs.discord.com/developers/components/reference](https://docs.discord.com/developers/components/reference)

## Platform Limits + Transport Detail (SKILL.md excerpt)

- Slack restricts **commercially distributed** non-Marketplace apps to 1 req/min for `conversations.history`/`conversations.replies` with max 15 objects per response, existing installations included since 2026-03-03. Design bots to cache aggressively or pursue Marketplace approval. Custom/internal apps are unaffected (50+ req/min, 1000 objects).
- New Slack classic apps cannot be created and legacy custom bots no longer work. Existing classic apps keep running: the [deprecation is paused](https://docs.slack.dev/changelog/2025/12/08/classic-apps-deprecation-paused). Use granular bot tokens.
- Discord enforces 50 req/s global with per-route limits via `X-RateLimit-Bucket` headers. Pinning requires `PIN_MESSAGES` (`MANAGE_MESSAGES` alone is insufficient); creating scheduled events requires `CREATE_EVENTS`.

- For transport selection: WebSocket over HTTP/3 (RFC 9220) lacks browser support. Recommend standard WebSocket over HTTP/1.1 or HTTP/2 (RFC 8441) for production deployments.
- Evaluate WebTransport only when multiplexed streams without head-of-line blocking, unreliable datagrams, or connection migration are required; default to WebSocket for general real-time needs.

- Webhook signing: short-lived HMAC keys (15 min–24 hr) published via a signed JWKS-style endpoint reduce the blast radius of a leaked secret. Evaluate for new webhook producer implementations. Standard Webhooks spec (`webhook-id`/`webhook-timestamp`/`webhook-signature`) remains the interoperability baseline for producer-side signing. Source: [github.com/standard-webhooks/standard-webhooks](https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md)

## Per-Recipe Behavior (SKILL.md excerpt)

Behavior notes per Recipe:
- `webhook`: Must include HMAC-SHA256 (raw bytes), timestamp verification (≤5 min), idempotency key, DLQ, and Circuit Breaker. Return 2xx within 3 seconds.
- `bot`: Design command parser, slash commands, conversation state machine, and middleware chain. Includes LLM-native runner integration evaluation.
- `websocket`: Connection lifecycle, heartbeats, horizontal scaling (Redis session externalization), and WebSocketStream API evaluation.
- `adapter`: Cross-platform normalization. Normalize-in/Adapt-out pattern. CloudEvents envelope and AsyncAPI spec.
- `sse`: Unidirectional server-push with `Last-Event-ID` resume, heartbeat cadence tuned to proxy/LB idle timeouts, proxy/CDN buffering disabled, and long-polling fallback. For bidirectional low-latency use `websocket`; for HTTP request/response API use Gateway.
- `queue`: Message-queue producer/consumer wiring (envelope, DLQ, visibility timeout, partition/group keys, idempotent consumer). For streaming ETL pipeline design use Stream; for retry/backoff policy use Weave; for queue-depth SLO/alerting use Beacon.
- `rate`: Transport-level rate limiting and backpressure for messaging surfaces (token bucket / leaky bucket / sliding window, 429 + `Retry-After`, cost-based quotas, per-tenant isolation). For public REST/GraphQL rate limits use Gateway; for retry schedule design use Weave.
