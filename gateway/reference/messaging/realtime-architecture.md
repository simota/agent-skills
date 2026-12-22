# Real-time Architecture

## Transport Selection

| Transport | Use Case | Latency | Scaling | Browser Support |
|-----------|----------|---------|---------|-----------------|
| WebSocket | Bidirectional real-time | < 50ms | Complex (sticky sessions) | ✅ |
| SSE | Server → Client push | < 100ms | Simple (stateless) | ✅ |
| Long Polling | Fallback | 100-500ms | Simple | ✅ |
| WebTransport | Bidirectional, datagrams + streams over HTTP/3 | < 50ms | Complex | Chrome, Edge, Firefox; Safari on OS 26.4+. Ship a WebSocket fallback |
| Streamable HTTP (MCP) | Agent ↔ server with `POST` requests, JSON or SSE responses | < 100ms | Simple | Server-driven; native HTTP, no special browser API |

### Decision Tree

```
Is this an MCP / AI-agent transport?
├── Yes → Streamable HTTP
└── No
    │
    Need bidirectional communication?
    ├── Yes
    │   ├── High message volume? (>100 msg/sec)
    │   │   ├── Yes → WebSocket + message queue
    │   │   └── No → WebSocket (standalone)
    │   └── Need UDP-like unreliable delivery?
    │       └── Yes → WebTransport (HTTP/3 datagrams + streams)
    └── No (server push only)
        ├── Token-stream LLM output, dashboard, progress, notifications?
        │   └── SSE (Server-Sent Events) — default
        └── Legacy browser support required?
            └── Yes → Long Polling
```

### LLM / Agent Surface Cheatsheet

| Workload | Transport |
|----------|-----------|
| Plain LLM token streaming (OpenAI / Anthropic / Vercel AI SDK / LangChain delta stream) | SSE |
| Agent with tool-use approval, mid-stream interrupts, multi-turn dialog, multi-agent coordination | WebSocket |
| MCP server | Streamable HTTP, stateless: the [2026-07-28 spec](https://modelcontextprotocol.io/specification/2026-07-28/changelog) deprecates HTTP+SSE and removes the GET stream, protocol sessions, and `Last-Event-ID` resumption |

Rule: if the user can interrupt, approve, or hand off during the stream, plan for WebSocket from the start — retrofitting bidirectional control onto an SSE pipeline is a rewrite.

## WebSocket Server Design

- Heartbeat: server ping every 30s, terminate after one missed pong.
- Client reconnect: exponential backoff from 1s, capped at 30s, max 10 attempts, with jitter; reset the counter on a successful open; do not reconnect on close code 1000.
- Rooms: delete a room when its last member leaves.

## Horizontal Scaling

### Scaling Strategies

| Strategy | Pros | Cons | When to Use |
|----------|------|------|-------------|
| Sticky Sessions (IP hash) | Simple, no shared state | Uneven load, failover issues | < 10K connections |
| Redis Pub/Sub | Simple, proven | Single Redis = SPOF | 10K-100K connections |
| Redis Cluster | HA, scalable | Complex setup | 100K+ connections |
| NATS/RabbitMQ | Robust, features | Additional infra | Enterprise, complex routing |
| Dedicated (Socket.io Adapter) | Turnkey | Vendor lock-in | Rapid development |

## SSE (Server-Sent Events)

Disable proxy buffering (`X-Accel-Buffering: no`), send a comment heartbeat every 15s, and release the connection on client close.
