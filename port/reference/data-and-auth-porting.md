# Data and Auth Porting

How to translate web storage, API, and auth flows into native iOS and Android equivalents — with offline tiers and security in mind. Platform API names and versions → `native-stack-defaults.md`.

---

## Storage Classification

Classify every web storage usage from `web-analysis-checklist.md` Section 5 into one of four classes. Each class has a fixed native target.

| Class | Examples | iOS target | Android target |
|-------|----------|------------|----------------|
| **Secret** | Auth tokens, refresh tokens, payment tokens, biometric-protected data | Keychain (`kSecClassGenericPassword`, optional `kSecAttrAccessControl` with biometry) | Tink-encrypted DataStore (Android Keystore-backed key); biometric gating via BiometricPrompt |
| **Personal** | User profile, drafts, app-specific user-generated content | SwiftData / Core Data (encrypted at rest via NSFileProtection) | Room with SQLCipher if regulated, otherwise default Room |
| **Cache** | API responses, images, search results, server-state cache | URLCache + per-feature cache dir | OkHttp cache; Room as feature cache |
| **Preference** | Theme, locale, notification toggles | UserDefaults (or `@AppStorage`) | DataStore Preferences |

**Rules:**
- Never store **Secret** data in UserDefaults / SharedPreferences.
- `EncryptedSharedPreferences` is deprecated; do not specify it.
- OAuth client secrets never ship in the app. PKCE replaces them.
- iOS `UserDefaults`, file-timestamp, boot-time, disk-space, and active-keyboard APIs need Required Reasons declarations — see `regulatory-checklist-2026.md` A.1.
- SwiftData for new iOS 17+ projects; Core Data when iOS 16 support, advanced predicates, `NSFetchedResultsController`, or performance-critical paths are needed.

---

## Offline Tiers

| Tier | Description | When to choose | iOS | Android |
|------|-------------|----------------|-----|---------|
| **T0** | Read cache only | Online-first product, minimal offline | URLCache | OkHttp cache |
| **T1** | Local read persistence | App must show data when offline | SwiftData / Core Data as cache | Room as cache |
| **T2** | Optimistic writes + queue | Users edit offline | Repository + write queue + `BackgroundTasks` retry | Repository + WorkManager retry |
| **T3** | Full sync (CRDT or server reconciliation) | Multi-device collaboration | CRDT lib or custom diff | Same |

**Decide tier per data domain.** Auth tokens are always present (effectively T1). User profile may be T1. Drafts / unsent posts are T2. Collaborative documents are T3. Don't over-design — T2/T3 is real engineering work.

### Sync strategy (T2 / T3)

| Strategy | When |
|----------|------|
| **Last-write-wins** (server timestamps) | Single-device or low-collision data; default for T2 |
| **Per-field merge** | Forms, profiles |
| **Server reconciliation / client rebase** | Custom domain rules; server returns canonical state |
| **CRDT** | Multi-device collaborative editing with offline writes |
| **OT** | Text editing that needs server-side sequence guarantees |

T3 is rarely justified for a port — usually T2 with last-write-wins is enough. A CRDT alone does not solve authorization, schema migration, or tombstone GC; design those explicitly.

### Repository rules

- The Repository decides which tier serves the read; the ViewModel never calls the network directly.
- Offline-aware reads emit from the disk cache, then refresh in the background.
- Writes go: optimistic in-memory → persist to disk → enqueue network → reconcile on success.

---

## Auth Porting

### Default

- Plan Passkey + fallback (password / OAuth) at MVP: `ASAuthorizationController` on iOS, Credential Manager on Android.
- Migrate password sign-in users to Passkeys with a soft prompt after first successful sign-in.
- Hand off Secure Enclave + Keychain key-attestation specifics to `Crypt`.

### From web cookie sessions

1. **Do not reuse the cookie on mobile.** WebView cookie stores are separate from native URLSession / OkHttp. Cookie-bridge designs are reserved for legacy recovery cases that have run out of better options.
2. Add a token-based mobile login flow on the backend (or BFF). Issue access + refresh tokens and store them per the Secret class.
3. Implement refresh-on-401 with locking (refresh in-flight, queue concurrent requests).

### From web JWT in localStorage

1. Treat it as a security debt to repay on mobile: same tokens, **secure** storage.
2. Plan to migrate the web off localStorage in parallel (or sooner).

### OAuth / OIDC

- **PKCE is mandatory for native OAuth/OIDC.** Use the system browser (`ASWebAuthenticationSession` / Custom Tabs + AppAuth), never an embedded WebView.

### Sign in with Apple (SIWA)

- App Store guideline 4.8: an app that uses a third-party or social login for the primary account must also offer a login service that limits collection to name + email, lets the user keep the email private, and does not collect app interactions for advertising without consent.
- SIWA satisfies this and is the default. A custom "privacy-equivalent" alternative needs a documented rationale — it draws reviewer scrutiny.
- Provide the same scopes the other providers offer and handle private-relay email forwarding.

### Magic-link / Email-link login

1. Email contains a Universal Link (iOS) and App Link (Android), not a custom scheme.
2. App receives the URL → extracts token → exchanges for session → tokens go to secure storage.
3. Token TTL ≤ 15 minutes; one-time use; server-side enforced.
4. Email click-tracking wrappers (SendGrid / Mailgun) break Universal Links — coordinate domain handling.

### Biometric gating

Use biometrics for **re-authentication**, not initial login. Fallback is the device passcode / credential. Never bypass platform biometric APIs with custom UI; reject any "tap fingerprint" mockups.

### Logout completeness

| Step | iOS | Android |
|------|-----|---------|
| Server-side token revocation | API call | API call |
| Secure storage clear | Keychain item delete | Encrypted DataStore clear + Keystore key delete |
| Local cache wipe (optional) | SwiftData / Core Data wipe | Room database delete |
| Push token unregister | APNs token unregistered server-side | FCM token unregistered server-side |
| Analytics user reset | Analytics SDK reset | Analytics SDK reset |
| Credential state (if revoking) | Keychain Passkey delete | Credential Manager `clearCredentialState()` |
| Navigate to login | Coordinator → root | NavController `popUpTo(start)` |

---

## API Client Redesign

| Issue | Mobile-friendly redesign |
|-------|--------------------------|
| Many small requests per screen | Compose into a single `screen-data` endpoint or a Mobile BFF |
| Large list responses without pagination | Pagination, page size ~20-50 |
| Large image payloads | Server-side resize variants, signed CDN URLs |
| Server-rendered HTML in responses | JSON only; render in native |
| Cookies for state | Tokens in `Authorization` header |
| No retry / offline guidance | `Retry-After`, `ETag` / `Last-Modified` for conditional fetches |
| Web-only fields (HTML body, CSS classes) | Strip; replace with platform-native rendering directives |
| GraphQL operations sent as full text | Persisted-query allowlist (client sends the hash) |

Hand off the redesign list to `Gateway` for the OpenAPI / GraphQL SDL specification. Redact tokens in every logging layer. Certificate pinning needs a backup pin and a rotation plan.

---

## Push and Deep Links

- Server payload schema must support APNs and FCM. Design it at blueprint, not afterwards.
- Show a soft pre-prompt before the system notification dialog on both platforms; an iOS denial can only be reversed in Settings.
- Live Activities: max 8h active + 4h stale, payload ~4KB, no advertising copy.
- Firebase Dynamic Links is shut down — host AASA / `assetlinks.json` directly; deferred deep links need a measurement partner (AppsFlyer, Adjust, Branch).
- Routing: receive URL → parse to a typed `Route` → Coordinator / NavController navigates. If unauthenticated, gate then replay.

---

## Output Skeleton

```markdown
# Data and Auth Porting Plan: <App Name>

## Storage Classification
| Web mechanism | Class | iOS target | Android target |
| …             | …     | …          | …              |

## Offline Tiers
| Domain | Tier | Reasoning |
| Auth   | T1   | …         |
| Profile| T1   | …         |
| Drafts | T2   | …         |

## API Client
- iOS: URLSession + interceptor pattern, refresh-on-401, cert pinning
- Android: Retrofit + OkHttp, Auth Interceptor, Authenticator for refresh

## Auth Flow
- Provider: …
- Web pattern: …
- Mobile redesign: tokens in Keychain / Tink-encrypted DataStore + Android Keystore
- OAuth/OIDC + PKCE
- Third-party login offered: … → SIWA (default) or documented equivalent
- Magic link: Universal Link / App Link
- Biometric re-auth: ✓ on N flows

## Push
- APNs payload: …
- FCM payload: …
- Server schema: …

## Deep Links
- Universal Links: ✓
- App Links: ✓
- Routes: [list]

## Sync Strategy
- T2 domains: [list], strategy: last-write-wins
```

Consumed by `Native`, `Schema`, `Gateway`, `Builder`.
