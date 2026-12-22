# Web Analysis Checklist (SURVEY phase)

Use this checklist to audit a web codebase before producing any native architecture mapping. Every blueprint section downstream depends on the survey being concrete and grounded in the actual codebase, not assumed.

---

## 1. Stack Detection

From manifests, lockfiles, build config, and workspace config. Read `.env*` for **key names only, never values**.

**Output:** Framework, version, language (JS/TS), build tool, monorepo layout, Node baseline.

---

## 2. Routing & Rendering

**Output:** Route inventory (path → component → auth-gating → render-mode), with screen-count, lazy-loaded boundaries, layout hierarchy, redirect targets, and query params semantically used as state.

> **Why this matters:** SPA history-stack semantics do not map 1:1 to iOS `NavigationStack` or Compose `NavHost`. RSC / SSR boundaries collapse on mobile — every route becomes client-driven and pulls data through the API client.

---

## 3. State Management

Cover global stores, server-state libraries, form state, context / signals, and persistence middleware (what gets persisted, and where).

**Output:** Store inventory with count, scope (global / feature / local), persistence flag.

---

## 4. Data Layer & API Clients

Cover HTTP / GraphQL clients (interceptors, retry, auth injection, persisted queries), WebSocket / SSE lifecycle, uploads, pagination, caching TTLs, and real-time subscriptions.

**Output:** API surface (endpoints + payloads + auth), real-time channels, upload flows, pagination patterns. Flag mobile-unfriendly endpoints (chatty, large payloads, no pagination).

---

## 5. Storage Usage

| Mechanism | Sensitivity | Native equivalent (preview) |
|-----------|-------------|----------------------------|
| `localStorage` | Plaintext, persistent | UserDefaults (iOS, non-secret) / DataStore (Android, non-secret) |
| `sessionStorage` | Plaintext, tab-scoped | In-memory state only |
| `cookies` (HTTP-only) | Server-managed | Translate to token-in-Keychain / Tink-encrypted DataStore (Keystore) |
| `cookies` (JS-readable) | Mixed | **Never reuse**; redesign as token storage |
| `IndexedDB` | Plaintext (queryable) | Core Data / SwiftData (iOS), Room (Android) |
| `Cache API` / Service Worker | HTTP responses | URLCache / OkHttp cache, plus Tier-T1+ for offline |
| `BroadcastChannel` / `SharedWorker` | Cross-tab | Not portable; redesign as in-process eventing |

**Output:** Storage inventory with classification: secret / personal / cache / preference. Each row maps to a native target in `data-and-auth-porting.md`.

---

## 6. Auth Flow

Capture provider, identity flow, token model and **storage location**, MFA, session lifecycle (idle timeout, server-revoked logout), SSO, and sensitive flows (password reset, account deletion, email change, payment).

**Output:** Auth flow diagram (textual is fine), with token-storage location and lifecycle.

> **Critical:** If auth uses `localStorage`-stored JWT, this **must** move to Keychain / Tink-encrypted DataStore (Keystore) in the port. Never replicate insecure web patterns.

---

## 7. Third-Party SDKs and Web-Only APIs

For every dependency in `package.json` or external `<script>` tag, classify:

| Class | Examples | Native action |
|-------|----------|---------------|
| Has native SDK | Stripe, Sentry, Mixpanel, Amplitude, Segment, Firebase, OneSignal, Auth0 | Map to native SDK; verify min-OS support |
| Web-only with REST API | Many analytics/marketing tools | Replace with native SDK if available; otherwise direct REST calls |
| Web-only and no native path | Some embed widgets, browser-only libs | Flag as risk: redesign or drop feature |
| Browser API direct | `navigator.geolocation`, `navigator.mediaDevices`, `navigator.bluetooth`, `WebRTC`, `WebUSB`, `WebGL`, `Web Audio API`, `Web Share API`, Service Worker, Push API, `BroadcastChannel`, `File System Access API` | Map to platform equivalent; some have no Android/iOS equivalent |

**Output:** SDK / Web-API inventory with native-mapping verdict per row. Any "no native path" entry is a parity-matrix risk.

---

## 8. Build, Bundle, and Performance

Cover bundle size (initial + per-route), lazy boundaries, asset pipeline, i18n locales and RTL, a11y baseline, and PWA features (service worker, install prompt, push, background sync).

**Output:** Performance budget data (cold load, INP), lazy-route count (informs feature modules), i18n locale list, a11y baseline.

---

## 9. Domain Logic Concentration

For each major feature, identify where the business rules live:

- Pure functions in `lib/` / `utils/` / `domain/` → strong KMP candidates
- Hooks / composables / pinia stores → mostly UI-coupled, do not port logic directly
- Backend-only rules → do not touch in port
- Form validation → re-implement in native validation layer

**Output:** "Pure logic" inventory — rules that could be reused via Kotlin Multiplatform if hybrid is on the table. (Even if pure-native is the chosen path, this list helps the implementer understand which rules to mirror exactly.)

---

## 10. Web-Native Capability Gaps

Identify web features that have **no direct native counterpart** and must be re-conceived:

- Print-to-PDF (web `window.print()`)
- Browser file picker behavior (vs platform document picker)
- Right-click context menus
- Drag-and-drop with HTML5 DnD API
- Browser back-button semantics inside an SPA flow
- Multi-window / popup workflows
- URL-as-state-handle (deep state in querystring)
- Cross-tab synchronization
- Browser extension integration

Each becomes a parity-matrix entry with a verdict (`Adapted` to platform-native UX, or `Dropped`).

---

## SURVEY Output Skeleton

```markdown
# Web Survey: <App Name>

## Stack
- Framework / version: …
- Language: …
- Build tool: …
- Monorepo layout: …

## Routing
- Route count: N (auth-gated: M)
- Render modes: CSR=N SSR=N SSG=N RSC=N
- Top-level layouts: …

## State
- Global stores: …
- Server-state lib: …
- Persistence: …

## Data
- API style: REST / GraphQL / mixed
- Real-time: …
- Pagination patterns: …
- Mobile-unfriendly endpoints: [list]

## Storage
- Secret data targets: …
- Personal data targets: …
- Cache targets: …

## Auth
- Provider: …
- Flow: …
- Token storage: …
- Sensitive flows: …

## Third-party SDKs
| SDK | Native SDK? | Min-OS | Verdict |
| …   | …           | …      | …       |

## Web-only API usage
| API | Native equivalent | Verdict |
| …   | …                 | …       |

## Domain logic concentration
- Pure modules: …
- UI-coupled rules: …

## Capability gaps (web-only)
- …

## Pre-MAP risks
- …
```

This survey is the input to `MAP`. Do not skip ahead.
