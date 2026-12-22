# Regulatory Compliance Checklist (2026)

This file is the canonical regulatory checklist for any Web→Native porting blueprint. **Treat regulatory items as blueprint-time decisions, not pre-submission afterthoughts.** Late-stage rejection cycles cost 1-4 weeks per round.

Always verify against Apple/Google/EU primary sources before final submission. Regulatory pages move and dates shift; this is a *starting* checklist, not an authoritative legal source.

---

## A. Apple — App Store / iOS

### A.1 Privacy Manifest (`PrivacyInfo.xcprivacy`)

**Status:** Mandatory for new apps and updates. Commonly used third-party SDKs must ship their own Privacy Manifest (App Store Connect rejects submissions otherwise).

What goes in the manifest:

| Section | Required when |
|---------|---------------|
| `NSPrivacyAccessedAPITypes` | App or any linked SDK uses a "Required Reasons API" |
| `NSPrivacyTracking` | App tracks across apps/sites |
| `NSPrivacyCollectedDataTypes` | App collects PII or device data |
| `NSPrivacyTrackingDomains` | Tracking domains contacted by the app |

Required Reasons API categories: `UserDefaults`, file timestamp, system boot time, disk space, active keyboards. Take each reason code from Apple's [required reason API list](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api) and match it to the actual use; codes are not interchangeable between categories, and an app-only code does not cover App Group or SDK access.

Port deliverable: list every API call and the chosen reason code. Hand to `Cloak` for review.

**Note:** Keychain itself is currently *not* in the Required Reasons API list, but stored data classifications still go into `NSPrivacyCollectedDataTypes`.

### A.2 App Tracking Transparency (ATT)

- Required if the app tracks across third-party apps or websites.
- Name third-party recipients ("shared with Meta", "shared with Google") rather than generic "service providers".

### A.3 Sign in with Apple (SIWA)

- Guideline 4.8: an app that uses a third-party or social login for the primary account must also offer a login service that limits collection to name + email, lets the user keep the email private, and does not collect app interactions for advertising without consent. SIWA satisfies this.
- **Practical guidance:** offering SIWA remains the safest path. Custom "privacy-equivalent" alternatives draw reviewer scrutiny.

### A.4 5.1.2(i) — Third-party AI disclosure

If the app sends user data to a third-party AI (OpenAI, Anthropic, Google, etc.):

- Disclose the AI provider **by name** (no generic "service providers")
- Disclose the **purpose** of the data sharing
- Obtain **explicit consent** before transmission

**On-device AI** (Core ML, Foundation Models) is exempt from disclosure. Network-bound AI is in scope.

Port deliverable: a UI flow that names the provider, explains the purpose, and captures consent before any AI request — included in MVP, not retrofitted.

### A.5 IAP / external payment links

- US (since 2025-05): External payment links / CTAs are allowed in the app per court ruling — App Review Guidelines updated.
- Other regions: still subject to standard IAP requirements unless DMA / local law applies.
- Apple still requires that parallel IAP option be offered for "consumable" categories.

### A.6 DMA (EU)

- One set of EU business terms for every developer since **2026-10-01**. The per-install Core Technology Fee, the initial acquisition fee, and the store services fee are gone.

| Distribution / payment | Rate | Small Business, Mini Apps Partner, Video Partner, and subscriptions after year 1 |
|---|---|---|
| App Store, Apple In-App Purchase | 26% | 15% |
| App Store, alternative payment processing | 20% | 10% |
| App Store, link-out purchases | 15% | 10% |
| Alternative marketplace or web distribution | 5% Core Technology Commission | — |

- The newsroom text names the subscription-after-year-1 reduction for the IAP row only; confirm the other rows in the signed terms.
- **Port action:** decide whether the app distributes via App Store only, alternative marketplaces, or web-direct in EU. Record the fee implications in the finance handoff.
- Source: [Apple Newsroom, 2026-08-18](https://www.apple.com/uk/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union/).

### A.7 EU DSA Trader Status

- All developers must declare trader status in App Store Connect — including non-EU developers and those not selling in EU. Non-compliant apps are removed from EU storefronts.

### A.8 Age Rating — 5-tier

- Tiers: **4+, 9+, 13+, 16+, 18+**. App Store Connect blocks submissions and updates for apps that have not answered the current questionnaire.
- The questionnaire covers in-app controls, capabilities, medical or wellness topics, violent themes, and a manual higher rating for a minimum age requirement.
- **Declared Age Range** API — apps receive only an age band (not birthday) for child-appropriate content gating.
- State and country age laws (Texas SB2420, Utah, Louisiana, Brazil, Australia, Singapore) add duties: honor the declared age category, and use the PermissionKit Significant Change API when the age rating changes. Texas SB2420 is under litigation and has been enjoined and reinstated; check [Apple Developer News](https://developer.apple.com/news/) for the current state before release.

### A.9 Health, Children, Sensitive Categories

- HealthKit data: cannot be used for advertising; cannot be stored in iCloud Drive; cannot write fake data.
- Kids Category: stricter rules on data collection, advertising, and required parental gates.
- **Loan apps (2025-11):** APR cap 36%; cannot demand full repayment within 60 days.
- **Creator / UGC apps (2025-11):** must implement age-aware content restrictions.
- **Copycat apps (2025-11):** impersonating brand/icon/product is now an explicit rejection cause.

### A.10 SDK and deployment-target floor

- Since 2026-04-28: App Store Connect uploads need Xcode 26 or later with the iOS 26 / iPadOS 26 / tvOS 26 / visionOS 26 / watchOS 26 SDK. Since 2026-09-09 uploads must target iOS 13 or later.
- **From April 2027**: iOS & iPadOS 27 SDK or later (and the matching tvOS / visionOS / watchOS 27 SDKs), and a deployment target of iOS 15 or later.
- Builds made with a beta Xcode are rejected at App Review.
- **Default Liquid Glass adoption**: apps built with the iOS 26 SDK or later get Liquid Glass on native UI components. Audit visual regressions on legacy screens at adoption time.
- Sources: [Upcoming Requirements](https://developer.apple.com/news/upcoming-requirements/); [Submit your apps](https://developer.apple.com/app-store/submissions/).

---

## B. Google — Play Store / Android

### B.1 Target API Level

- New apps and updates must target **API 36 (Android 16)** or higher since 2026-08-31. Wear OS and Android Automotive OS: API 35. Android TV and Android XR: API 34.
- Existing apps must target at least API 35 to stay discoverable to new users on newer Android versions.
- Source: [Play Console Help](https://support.google.com/googleplay/android-developer/answer/11926878).

### B.2 16KB Page Size

- Apps targeting API 35+ must support **16KB memory page size** on 64-bit devices. **From 2027-02-01, non-compliant updates cannot be released.**
- Port action: audit all NDK-using SDKs (image processing, ML Kit, maps, crypto, gaming engines). Reject any that don't ship 16KB-aligned binaries. AGP 8.5.1+ with NDK r28+ aligns by default; legacy packaging pipelines that strip alignment from AAB→APK are a known root cause.
- Source: [Support 16 KB page sizes](https://developer.android.com/guide/practices/page-sizes).

### B.3 Edge-to-Edge enforcement (API 36)

- `R.attr#windowOptOutEdgeToEdgeEnforcement` is deprecated and disabled at targetSdk 36.
- Port action: design every screen with `Modifier.windowInsetsPadding()` / `WindowInsets.systemBars` from day 1.

### B.4 Predictive Back

- targetSdk 36: predictive back gesture animations are default ON for back-to-home, cross-task, and cross-activity.
- `onBackPressed()` is no longer dispatched. Use `OnBackPressedDispatcher` / `BackHandler`.

### B.5 Adaptive / Large screen forced resizability (API 36)

- For sw 600dp+ displays at targetSdk 36:
  - `screenOrientation`, `resizableActivity`, `minAspectRatio`, `maxAspectRatio` ignored
  - `setRequestedOrientation()` / `getRequestedOrientation()` ignored
- Exceptions: games (`appCategory="game"`), screens < sw 600dp, user override.
- Temporary opt-out: `PROPERTY_COMPAT_ALLOW_RESTRICTED_RESIZABILITY` (expires API 37).

### B.6 Photo & Video permission policy

- Apps holding `READ_MEDIA_IMAGES` / `READ_MEDIA_VIDEO` for non-essential reasons are out of policy. Use **Photo Picker** instead for one-shot / limited media use.
- Declaration form via Play Console required if broad media access is essential.

### B.7 Data Safety form

- Mandatory for all apps including Internal Testing tracks.
- `Settings.Secure.ANDROID_ID` is classified as "Device or other IDs" and must always be disclosed. SDK provider's own use counts as third-party transfer (Sharing).

### B.8 Foreground Service Types (API 34+)

- Manifest must declare service type with matching permission.
- API 35+: `dataSync` and `mediaProcessing` capped at **6 hours per 24 hours**.
- Background-initiated foreground services restricted since API 31.

### B.9 AI Content Policy

- Google Play requires:
  - Visible labeling of AI-generated content (chat, image, music)
  - Listing description must indicate AI usage
  - **AI content moderation** mechanisms (against CSAM, deceptive content)
  - Stricter requirements for kid-targeted apps
- Penalties: warnings + 7-14 day blocks for minor; suspension for major violations.

### B.10 Google Play Billing / external

- Since 2026-06-30 (US, EEA, UK first; other markets staggered) the service fee and the billing fee are separate: 10% service fee on the first $1M of annual earnings and on auto-renewing subscriptions, plus a 5% billing fee only when Play billing is used. Verify the rate above $1M and the target market's rollout before writing the finance handoff.
- Source: [Android Developers Blog, 2026-06](https://android-developers.googleblog.com/2026/06/play-expanded-billing.html).

### B.11 Credential Manager (recommended path)

- Credential Manager + Passkeys is the recommended sign-in surface, integrating Passkey, Password, and Sign-in-with-Google.
- Passkey eligibility: API 28+.

---

## C. Cross-Cutting Regulations

### C.1 EU Accessibility Act (EAA)

- **In force since 2025-06-28** for all apps sold in the EU (regardless of company HQ location).
- Technical reference: **EN 301 549** (incorporates **WCAG 2.1 Level AA** plus mobile-specific extensions).
- Existing services have until **2028-06** for grandfathered compliance, but any major update during the grandfather window triggers immediate compliance.
- Exception: micro-enterprises (< 10 employees and < €2M turnover).
- Penalties: up to €3M + market exclusion + business suspension.
- Four obligations: comply / document / maintain / report.

### C.2 Children-targeted regulation

- US state laws (Utah, Texas, etc.): age-verification mandates.
- Apple/Google now provide age-band APIs to apps; verification largely OS-mediated.
- Kids-category apps face stricter ad / data / parental-consent rules across both stores.

### C.3 Fintech / Crypto

- App Store 3.1.5(b): per-country license proof required.
- Apple submission lead time: weeks-to-months for novel fintech/crypto.
- US loan apps (App Store, 2025-11): 36% APR cap, no 60-day balloon.
- Banking apps: biometric + Passkey is effectively required.

### C.4 Privacy laws (GDPR / CCPA / others)

- Hand off to `Cloak` for DPIA, consent flows, DSR endpoints, retention schedules.
- Mobile-specific concerns:
  - Default-opt-in tracking is not allowed in EU
  - Consent must be revocable in-app (Settings deep link to revoke)
  - Cross-border data transfer disclosure (esp. AI APIs hosted in US)

### C.5 EU AI Act (Regulation (EU) 2024/1689)

- **Article 50 transparency obligations apply** (since 2026-08-02): label AI interactions, disclose deepfakes, mark AI-generated synthetic content as machine-readable. The marking transition for systems on the market before 2026-08-02 ended on 2026-12-02.
- Enforcement timeline, GPAI duties, and penalty tiers → `canon/reference/regulatory-gdpr-eu-ai-act.md`.
- **Port action**: if the app uses third-party GPAI (OpenAI, Anthropic, Google) or ships AI-generated content, plan disclosure UI flows alongside App Store 5.1.2(i) / Google Play AI Content Policy. Confirm provider's GPAI documentation status.

### C.6 Japan APPI Amendment (Act No. 56 of 2026)

- Promulgated 2026-07-17. Main provisions take effect on a Cabinet Order date no later than **2028-07-17**.
- Adds under-16 legal-representative involvement, biometric-data notice and suspension rights, a consent exception for statistical creation, and administrative surcharges.
- **Port action**: if the app targets Japanese users and collects biometric / children's / AI-training data, hand off to `Cloak` for the transition plan. Details → `cloak/reference/appi-japan.md`.

---

## D. Pre-Submission Gate Checklist

Run this before any TestFlight External / Play Closed Testing build.

### iOS

- [ ] `PrivacyInfo.xcprivacy` present and complete
- [ ] All linked third-party SDKs ship Privacy Manifests
- [ ] ATT prompt (if tracking) discloses recipients by name
- [ ] SIWA (or privacy-equivalent) offered alongside any social login
- [ ] AI disclosure UI flow per 5.1.2(i) (if third-party AI used)
- [ ] Age Rating questionnaire answered (5-tier)
- [ ] DSA trader status declared
- [ ] DMA fee model confirmed (if EU distribution)
- [ ] Built with the required SDK (iOS 26; iOS 27 from April 2027)
- [ ] If health / kids / fintech / loan / creator: domain-specific rules verified

### Android

- [ ] targetSdk = **36**
- [ ] 16KB-aligned native libraries (updates blocked from **2027-02-01**)
- [ ] Edge-to-edge layout (no opt-out at API 36)
- [ ] Predictive back wired via `BackHandler` / `OnBackPressedDispatcher`
- [ ] Foreground service types declared
- [ ] Photo Picker used (or media permission declaration filed)
- [ ] Data Safety form complete and accurate (incl. ANDROID_ID classification)
- [ ] Credential Manager wired for sign-in
- [ ] AI content labeled in app + listing (if applicable)
- [ ] Adaptive layout for sw 600dp+ (mandatory at API 36)
- [ ] Deprecated `BottomAppBar` replaced (`DockedToolbar` / `FloatingToolbar`)

### Cross

- [ ] EAA conformance (EN 301 549 / WCAG 2.1 AA) for any EU sale
- [ ] Per-country fintech license (if regulated)
- [ ] Privacy policy URL valid in both stores
- [ ] EU AI Act — if app integrates GPAI: provider's GPAI docs confirmed; **Article 50 transparency labeling** in place
- [ ] Japan APPI amendment — if app collects biometric / children's / AI-training data in Japan, transition plan with Cloak

---

## E. Output Skeleton

```markdown
# Regulatory & Privacy Compliance Plan: <App Name>

## Apple (iOS)
### Privacy Manifest
- Required Reasons API declarations: …
- 3rd-party SDKs Privacy Manifest status: …
- Tracking domains: …

### ATT
- Tracking? yes/no
- 3rd-party recipients: …

### SIWA / Auth
- Social logins offered: …
- SIWA included: yes/no (rationale)

### AI Disclosure (5.1.2(i))
- Third-party AI used: …
- Disclosure UI flow: …
- Consent capture: …

### IAP / Payment
- Standard IAP / external link / mixed
- DMA EU: …

### Age Rating
- Questionnaire completed (5-tier): yes/no
- Declared Age Range API: yes/no

### Domain-specific (if applicable)
- Health / Kids / Fintech / Crypto / Loan / Creator: …

## Google (Android)
### Target / 16KB
- targetSdk: 36
- 16KB native libs: yes/no (audit list)

### Edge-to-edge / Predictive Back
- Implementation: …

### Photo & Video
- Photo Picker / Permission declaration: …

### Data Safety
- Form completion: …
- ANDROID_ID classification: …
- 3rd-party Sharing classification: …

### Foreground Service Types
- Types declared: …

### Credential Manager / Passkey
- Implementation: …

### AI Content Labeling
- In-app: …
- Listing description: …

## Cross-cutting
- EAA conformance: …
- Per-country licenses: …
- Privacy law (GDPR/CCPA): handoff to Cloak

## Pre-submission gates
- iOS: [checklist results]
- Android: [checklist results]

## Open / Blocking items
- …

## Handoffs
- Cloak: privacy data flow + DPIA
- Crypt: token / Passkey storage architecture
- Canon[regulatory]: regulatory mapping (SOC2 / PCI-DSS / HIPAA)
- Launch: submission timeline & rollback
```

---
