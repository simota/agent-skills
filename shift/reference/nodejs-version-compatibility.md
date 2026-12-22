# Node.js Version Compatibility

Feature availability by Node.js version for backend modernization.

## LTS Timeline

As of 2026-12-22, Node.js 26 is the Active LTS, 24 and 22 are in Maintenance LTS, and 20 and earlier have reached End-of-Life. Node.js 27 is in the alpha phase of the new yearly schedule. Sources: [release schedule](https://github.com/nodejs/Release/blob/main/schedule.json), [nodejs.org](https://nodejs.org/en/about/previous-releases).

| Version | Codename | Status (2026-12) | Released | Active LTS from | Maintenance from | EOL |
|---------|----------|------------------|----------|-----------------|------------------|-----|
| 20.x | Iron | **EOL** | 2023-04-18 | 2023-10-24 | 2024-10-22 | 2026-04-30 |
| 22.x | Jod | Maintenance LTS | 2024-04-24 | 2024-10-29 | 2025-10-21 | 2027-04-30 |
| 24.x | Krypton | Maintenance LTS | 2025-05-06 | 2025-10-28 | 2026-10-20 | 2028-04-30 |
| 26.x | Lithium | **Active LTS (recommended)** | 2026-05-05 | 2026-10-28 | 2027-10-20 | 2029-04-30 |
| 27.x | — | Alpha | 2027-04-22 (planned) | 2027-10-20 (planned) | — | 2030-04-30 |

## Feature Matrix

Node 20 is listed for legacy reference only. New projects target Node 26 LTS; features listed for 24 also apply to 26, which adds native `Temporal`.

| Feature | Node 20 (EOL) | Node 22 | Node 24 | Replaces |
|---------|---------------|---------|---------|----------|
| Native `fetch` (stable) | ✅ | ✅ | ✅ | node-fetch, axios |
| Native test runner (`node:test`) | ✅ | ✅ | ✅ | jest, mocha (simple suites) |
| `--watch` mode | ✅ | ✅ | ✅ | nodemon |
| `crypto.randomUUID` | ✅ | ✅ | ✅ | uuid |
| `structuredClone` | ✅ | ✅ | ✅ | lodash.cloneDeep |
| `--env-file` flag | ✅ | ✅ | ✅ | dotenv |
| Native WebSocket client (stable in 22.4+) | ❌ | ✅ | ✅ | ws |
| `fs.glob` / `fs.promises.glob` | ❌ | ✅ | ✅ (stable) | glob package |
| `URLPattern` (global) | ❌ | ❌ | ✅ | path-to-regexp |
| TypeScript stripping (`.ts` direct exec) | ❌ | ✅ (default since 22.18; flag before) | ✅ (default for erasable syntax) | ts-node, tsx |
| `node:sqlite` (stable) | ❌ | ❌ (exp) | ✅ | better-sqlite3 |
| Permission model | ✅ (exp) | ✅ (exp) | ✅ (stable) | - |
| Single executable applications | ✅ (exp) | ✅ | ✅ | pkg |
| ESM by default | ✅ | ✅ | ✅ | - |
| Top-level await | ✅ | ✅ | ✅ | - |

## Upgrade Path Recommendations

### Node.js Upgrade Checklist

**From 18.x (EOL) → 22.x LTS (urgent):**
- [ ] Replace node-fetch with native `fetch`
- [ ] Remove dotenv in favor of `--env-file`
- [ ] Migrate to `node:test` for new suites (jest/mocha can remain)
- [ ] Audit OpenSSL v3-dependent code paths
- [ ] Run `npm audit` — no security patches will land on 18.x

**From 20.x (EOL 2026-04-30) → 24.x or 26.x LTS (urgent):**
- [ ] Replace `ws` with native WebSocket client (stable since 22.4)
- [ ] Enable Permission Model (stable in 24, experimental in 22)
- [ ] Consider Single Executable Applications for distribution
- [ ] Review experimental features that are now stable

**From 22.x → 24.x LTS:**
- [ ] **Replace `util.is*()` calls** — all except `util.isArray` were removed in 23; `util.isArray` is runtime-deprecated. Replace with `Array.isArray`, `typeof`, `instanceof`. Source: [Node.js deprecations](https://nodejs.org/api/deprecations.html)
- [ ] **Replace `SlowBuffer`** with `Buffer.allocUnsafeSlow(size)` — runtime-deprecated in 24, removed in 25.
- [ ] **Audit crypto key sizes** — OpenSSL 3.5 (Node 24) rejects RSA/DSA/DH < 2048 bits and ECC < 224 bits at runtime; update key generation and certificate validation logic.
- [ ] Adopt native TypeScript stripping (drop ts-node / tsx where erasable-only syntax is used)
- [ ] Replace `glob` package with `fs.glob` / `fs.promises.glob`
- [ ] Replace `path-to-regexp` (route matching) with global `URLPattern`
- [ ] Migrate `better-sqlite3` to `node:sqlite` for embedded/prototype use cases
- [ ] Re-run the full test suite (new V8 and npm majors)
- [ ] Drop runtime polyfills for Set methods, `Object.groupBy`, Iterator helpers, `Array.fromAsync` (all native)

## package.json Engine Specification

For new projects, target Node 26 LTS. For libraries and existing services, keep the floor at the oldest supported LTS (22, EOL 2027-04-30), or 24 to unlock native TypeScript stripping, `URLPattern`, and stable `node:sqlite`.

```json
{
  "engines": {
    "node": ">=22.0.0",
    "npm": ">=10.9.0"
  }
}
```

For projects using OIDC Trusted Publishing on npm, require Node ≥ 22.14.0 and npm ≥ 11.5.1 (Trusted Publishing prerequisites, per npm docs).
