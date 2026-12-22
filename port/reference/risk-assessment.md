# Risk Assessment

Quantified risks per blueprint. Every risk gets probability × impact × mitigation. Qualitative-only entries are not allowed. The rows below are seed values; re-score them against the survey.

---

## Scoring

| Probability | Score | Meaning |
|-------------|-------|---------|
| Very low | 1 | Edge case, unlikely |
| Low | 2 | Possible but mitigated |
| Medium | 3 | Likely to surface during development |
| High | 4 | Will surface; expect it |
| Very high | 5 | Will block delivery without action |

| Impact | Score | Meaning |
|--------|-------|---------|
| Trivial | 1 | Workaround, no schedule slip |
| Minor | 2 | Minor schedule slip |
| Moderate | 3 | Phase slip 1-2 weeks |
| Major | 4 | Phase slip 1+ month, scope cut |
| Critical | 5 | Project rework or blocked launch |

**Risk score = Probability × Impact** (1-25). Anything ≥ 12 is a red risk and must surface in the blueprint executive summary.

---

## Policy / Deadline Risks

Dates and sources → `regulatory-checklist-2026.md`.

| Risk | Prob | Impact | Score | Mitigation |
|------|------|--------|-------|------------|
| iOS 27 SDK not adopted by **April 2027** | 3 | 5 | 15 | Pin the SDK bump as a Phase 0 / 1 dependency; CI on the current Xcode |
| Privacy Manifest missing or incomplete (3rd-party SDK has no manifest) | 4 | 4 | 16 | Audit all SDKs at SURVEY; reject those without manifests; track manifest completeness as a P0 gate |
| Apple 5-tier Age Rating questionnaire unanswered | 2 | 5 | 10 | App Store Connect blocks submissions and updates for unanswered apps; add to Phase 0 checklist |
| App Store 5.1.2(i) AI disclosure UI missing for third-party AI usage | 4 | 5 | 20 | Design the consent UI flow at MVP; never ship a "stub" disclosure |
| Google Play targetSdk 36 not met | 2 | 5 | 10 | Verify all libs support API 36 before MVP |
| Google Play 16KB page size missed (updates blocked from **2027-02-01**) | 4 | 5 | 20 | Audit NDK libs at SURVEY; reject SDKs without 16KB binaries; verify AGP packaging preserves alignment |
| Photo Picker not adopted | 3 | 4 | 12 | Default to Photo Picker; declare media permission only when essential |
| Data Safety form inaccurate (incl. ANDROID_ID classification) | 3 | 4 | 12 | Hand off to Cloak; align with Privacy Manifest for cross-platform consistency |
| ATT (App Tracking Transparency) missed | 3 | 4 | 12 | Required if tracking; surface UX |
| IAP rules violated (external payment links) | 3 | 5 | 15 | Audit before submission; coordinate with Legal |
| EU AI Act Article 50 transparency labeling missing | 3 | 4 | 12 | Label AI interactions, mark synthetic content machine-readable, disclose deepfakes |
| EU Accessibility Act violation | 3 | 5 | 15 | Conform to EN 301 549 / WCAG 2.1 AA |
| EU DSA Trader Status not declared | 2 | 5 | 10 | Declare in App Store Connect even if not selling in EU |
| DMA fee model misconfigured for EU distribution | 2 | 4 | 8 | Confirm model per checklist A.6; coordinate with Finance |
| Children-targeted app missing Declared Age Range API or 5-tier rating | 3 | 5 | 15 | Verify against checklist A.8 |
| Japan APPI 2026 amendment ignored for JP-targeted apps | 3 | 4 | 12 | Plan the biometric / under-16 / surcharge transition with Cloak |
| Fintech / Crypto submission lead time underestimated | 4 | 4 | 16 | Add weeks-to-months buffer; per-country license proof; KYC/AML docs |
| Loan app over the 36% APR cap / full repayment within 60 days | 2 | 5 | 10 | Legal review at design |
| Restricted content (UGC, gambling, health) | 2 | 5 | 10 | Per-store policy review; legal review |
| Permission abuse (background location, etc.) | 3 | 4 | 12 | Justify each permission; remove unused |

---

## Architecture & Scope Risks

| Risk | Prob | Impact | Score | Mitigation |
|------|------|--------|-------|------------|
| Web routing translates poorly to native nav | 4 | 3 | 12 | MAP phase rigor; per-screen mapping table; user testing |
| Global Redux store ported as monolith | 3 | 3 | 9 | Decompose into per-feature ViewModels; document migration in MAP |
| Web SSR/RSC features lost on mobile | 4 | 2 | 8 | Adapt to client-rendered + API; flag in parity matrix |
| Browser-only APIs used (BroadcastChannel, WebUSB, etc.) | varies | varies | — | Per-API decision in survey; parity-matrix verdict |
| Liquid Glass layout breakage | 3 | 3 | 9 | Test against the current iOS simulator at MVP; or document explicit fallback |
| Edge-to-edge enforcement (API 36) — bottom UI overlapping system bars | 4 | 3 | 12 | `WindowInsets` handling from day 1 |
| Predictive Back default ON (API 36) — `onBackPressed()` not dispatched | 3 | 3 | 9 | `OnBackPressedDispatcher` / Compose `BackHandler` |
| Forced resizability (sw 600dp+ at API 36) — broken phone-only layouts | 3 | 3 | 9 | Adaptive layout testing on tablet / foldable |
| Swift 6 strict concurrency errors blocking build | 3 | 3 | 9 | Adopt incrementally; complete-checking on key modules |
| Compose Strong Skipping — instance-equality recomposition bugs | 3 | 3 | 9 | `kotlinx.collections.immutable` / `@Immutable`; profile recomposition |
| On-device AI not feasible on baseline devices | 2 | 3 | 6 | Feature-flag and gracefully degrade |
| Third-party SDK has no native counterpart | 3 | 4 | 12 | Replace, drop, or build wrapper; flag in survey |
| Native SDK requires higher min-OS | 3 | 3 | 9 | Choose alternative or raise baseline |
| Vendor SDK violates store policy | 2 | 5 | 10 | Switch vendor; do not ship |

---

## Security / Auth Risks

| Risk | Prob | Impact | Score | Mitigation |
|------|------|--------|-------|------------|
| Tokens / passkey stored in UserDefaults / SharedPreferences (insecure default port) | 4 | 5 | 20 | **Hard rule**: Keychain (iOS) / Tink-encrypted DataStore + Android Keystore. Never relax this |
| Login-service rule (guideline 4.8) unmet alongside third-party social login | 3 | 5 | 15 | Add SIWA at design time, in P1 |
| Session cookie reused on mobile | 3 | 4 | 12 | Replace with token flow; cookie sync only as last-resort recovery |
| Refresh-token race conditions during concurrent retry | 4 | 3 | 12 | In-flight refresh lock + queue |
| PKCE not implemented for OAuth | 3 | 4 | 12 | Mandatory for native OAuth; verify in PR |
| Biometric bypass exposes secret | 2 | 5 | 10 | Use system BiometricPrompt / LocalAuthentication APIs only |
| Cert pinning misconfigured (backup pin missing) | 2 | 4 | 8 | Pin + backup pin; rotation plan via remote config |

---

## Data, Offline & Performance Risks

| Risk | Prob | Impact | Score | Mitigation |
|------|------|--------|-------|------------|
| Online-only mindset ports to mobile | 4 | 3 | 12 | Mandatory offline-tier decision per domain |
| T2/T3 sync underestimated | 3 | 4 | 12 | Default to T1; only escalate when justified; design conflict policy |
| API too chatty / payload too large for mobile | 3 | 3 | 9 | `Gateway` redesign; combine endpoints; pagination; server-side resize |
| Cache invalidation diverges between platforms | 3 | 3 | 9 | Document per-feature TTL and invalidation rules |
| Local DB migration on app upgrade fails | 3 | 4 | 12 | Versioned schema migrations; tested rollback path |
| Cold start over the P1 exit gate | 3 | 3 | 9 | Defer non-essential init; lazy DI; startup profiler |

---

## Process & Delivery Risks

| Risk | Prob | Impact | Score | Mitigation |
|------|------|--------|-------|------------|
| Big Bang web shutdown attempted — no Strangler Fig | 3 | 5 | 15 | Phased shutdown, reversible up to step 4; see `migration-roadmap.md` |
| KMP / RN / Flutter sneaks back mid-project after pure-native commitment | 2 | 3 | 6 | `cross-platform-decision-tree.md` decision is journaled; revisit only at named triggers |
| Two-platform divergence drift across iOS / Android features | 4 | 3 | 12 | Single product owner; per-screen parity review; parity-matrix verdict tracked through phases |
| Store rejection cycle longer than expected (regulated category) | 4 | 3 | 12 | Buffer Phase 2-3 timelines; pre-flight `regulatory-checklist-2026.md` |
| Mobile rollback slower than web | 4 | 3 | 12 | Server-driven feature flags as primary mitigation; staged rollout from day 1 |

---

## Risk Matrix Output Skeleton

```markdown
# Risk Matrix: <App Name>

## Red (Score ≥ 12)
| ID | Risk | Prob | Impact | Score | Mitigation | Owner |
| R1 | localStorage tokens insecure | 4 | 5 | 20 | Keychain / Tink-encrypted DataStore (Keystore) | Native |
| R2 | Login-service rule (4.8) unmet | 3 | 5 | 15 | Add SIWA in P1 | Native + Launch |
| …  | …                                  | … | … | …  | …                                          | …          |

## Amber (Score 6-11)
| ID | Risk | Prob | Impact | Score | Mitigation | Owner |

## Green (Score ≤ 5)
| ID | Risk | Prob | Impact | Score | Mitigation | Owner |

## Top 5 mitigations to land in Phase 0
1. Define token storage policy and ship secure-storage abstraction
2. Confirm the login-service requirement (SIWA) and add to design system
3. Resolve any "no-native-SDK" third-party gaps before P1 scope freeze
4. Confirm offline-tier decision per data domain
5. Audit privacy manifest / Play data-safety alignment with Cloak
```

---

## When to Escalate

- Any Red risk that the user has not seen → surface in `## NEXUS_HANDOFF` and as `Pending Confirmations`.
- Any cluster of ≥ 5 Amber risks in one area (e.g., auth) → recommend a deep-dive (chain `Sentinel` for security, `Crypt` for tokens).
- Any risk that materially changes scope → update parity matrix and roadmap.

The risk matrix is a living document — updated at every blueprint revision.
