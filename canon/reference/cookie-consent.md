# Cookie Consent / Cookie Policy Review Reference

Purpose: Structured review methodology for cookie consent banners and cookie policy documents under EU ePrivacy Directive 2002/58/EC (Art. 5(3)), GDPR consent integration (Art. 4(11), 7), IAB TCF alignment, cookie categorization (strictly necessary / functional / analytics / marketing), and jurisdictional opt-in vs opt-out divergence (EU / UK / California / Japan). Surfaces banner-design and policy-text gaps that trigger DPA enforcement (CNIL, Garante, ICO) without empirical user testing.

## Consent Authority Baseline (verified 2026-12-22)

| Authority | Status | Review consequence |
|-----------|--------|--------------------|
| [IAB TCF v2.3](https://iabeurope.eu/all-you-need-to-know-about-the-transition-to-tcf-v2-3/) | Transition ended 2026-02-28 | A TC String created from 2026-03-01 without the `disclosedVendors` segment is invalid. Strings created earlier stay valid until the user renews or changes a choice. |
| [TCF Specifications v2.4 / Policies v5.0.b](https://iabeurope.eu/cmp-vendor-notifications/) | CMP deadline 2026-10-23 for web, 2027-02-23 for mobile app and CTV | Check the CMP shows the new Feature explanations (GVL `standardTexts`) and does not place Features next to controls that cannot be disabled. |
| EDPB consent-or-pay | Opinion 08/2024 covers large online platforms; the general guidelines were adopted in a consultation version and the [2026-2027 work programme](https://www.edpb.europa.eu/system/files/2026-02/edpb_work-programme_2026-2027_en.pdf) schedules the final text | Flag a binary "accept or pay" wall as High and check the current guideline status before citing it. |
| CJEU C-604/22 (2024-03-07) and Brussels Market Court (2025-05-14) | A TC String can be personal data; IAB Europe is a joint controller for recording preferences in it | TCF participation is risk reduction, not safe harbour. |
| Apple ATT | Binary prompt | ATT alone does not give GDPR granularity; an iOS app targeting the EU needs a consent flow as well. |
| UK PECR as amended by the Data (Use and Access) Act 2025 | In force since 2026-02-05 | New consent exemptions exist for statistical purposes and website appearance. Check the ICO storage-and-access guidance for their conditions; advertising-related analytics stays outside them. |

## Scope Boundary

- **Canon `cookie`**: cookie-banner UX/copy and cookie-policy review — categorization, consent legality, IAB TCF alignment, and jurisdictional logic.
- **Canon `privacy`**: full privacy-policy review. The cookie policy must align with the master privacy policy.
- **Canon `dpa`**: B2B processing contract. The cookie vendor list and DPA sub-processor list must match.
- **Canon `legal-gap`**: cross-document consistency across cookie list, privacy policy, DPA, and vendor list.
- **Cloak**: CMP, scanning, consent storage, and conditional-loading implementation. Canon hands the reviewed banner specification to Cloak.
- **Canon `gdpr`**: codebase compliance. Use it to verify that analytics and marketing scripts are blocked until the required consent exists.
- **Canon `regulatory` (follow-up recipe)**: SOC 2 / ISO 27001 mapping. Cookie consent typically maps to privacy and consent control families.

## Workflow

```
SCOPE     →  identify jurisdictions targeted (EU / UK / CH / CA / JP / US-states)
          →  inventory cookies and similar tech (localStorage, fingerprinting, pixels, SDKs)
          →  identify CMP in use (OneTrust / Cookiebot / Usercentrics / TrustArc / custom)
          →  identify TCF participation (yes/no; specification version; CMP ID)

SCAN      →  walk banner UX checklist (equal prominence, no dark pattern,
              reject-all parity, granular toggle, withdraw-consent path)
          →  walk cookie categorization (each cookie tagged: strictly necessary / functional /
              analytics / marketing; purpose, retention, vendor)
          →  walk policy-document checklist (categories, vendors, retention,
              cross-border transfer, opt-out mechanism, contact)
          →  walk TCF alignment if used (purposes 1-11, special features, vendor list)

ASSESS    →  per-jurisdiction legality (EU/UK opt-in pre-load; CA opt-out via GPC;
              JP changing-law analysis under amended APPI 2022 cookie-like rules)
          →  banner dark-pattern test (CNIL guidelines, EDPB 03/2022, ICO opinion)
          →  scanner-vs-policy diff (cookies on site not in policy; policy lists cookies not on site)

REPORT    →  per-finding risk level, regulator-decision/guideline citation, proposed wording

SUGGEST   →  banner copy redlines, missing categories, vendor disclosures, opt-out flow
```

## Cookie Categorization Decision Tree

```
Is the cookie strictly necessary for a service the user explicitly requested?
├─ YES → Strictly Necessary (no consent required under ePrivacy Art. 5(3) exemption)
│         Examples: session ID for logged-in user, CSRF token, load balancer affinity,
│                   shopping-cart contents during checkout
└─ NO → Consent required (EU/CH; UK unless a PECR exemption applies); notice + opt-out may suffice (US states, JP)
        ├─ Improves UX without being essential? → Functional / Preferences
        │   Examples: language preference, font-size choice, region selection
        ├─ Measures site usage in aggregate? → Analytics / Performance
        │   Examples: GA4, Plausible, Matomo, Hotjar, Clarity
        │   Note: even first-party analytics needs consent in EU (CNIL exempts only
        │   strict-config Matomo / AT Internet meeting tight criteria)
        └─ Targets advertising or cross-site tracking? → Marketing / Advertising
            Examples: Meta Pixel, Google Ads, LinkedIn Insight, retargeting,
                      affiliate cookies, fingerprinting, server-side conversion APIs
```

## Clause / Banner Checklist

> **Canonical privacy items** that overlap this banner checklist live in `legal-document-checklists.md`: P-09, P-11/G-08, P-13, and C-01/C-02. Treat those rows as the master statement and use the rows below for banner-specific UX gaps.

| Item | Source | Common gap | Risk |
|------|--------|------------|------|
| Banner appears before non-necessary cookies set | ePrivacy Art. 5(3); CNIL 2020 guidelines | GA4 fires on first paint before consent | High |
| Reject All as easy as Accept All | EDPB 03/2022; CNIL Cookie sanctions | "Reject" hidden in 2nd layer; only "Manage" visible | High |
| Granular consent per purpose | GDPR Art. 7; TCF purposes | Single "I agree" toggle | High |
| No pre-ticked boxes for non-necessary | Planet49 (CJEU C-673/17); ePrivacy | Analytics pre-ticked | High |
| Withdraw consent as easy as give | GDPR Art. 7(3) | "Cookie settings" link buried in footer only | Medium |
| Cookie list with purpose, retention, vendor | ePrivacy Art. 5(3) + GDPR Art. 13 | Generic "we use cookies" without enumeration | High |
| Consent record retention | GDPR Art. 7(1) accountability | No proof-of-consent log | Medium |
| Banner does not block essential content (UX dark pattern) | EDPB 03/2022 | "Wall" forces accept to read content | Medium-High |
| Consistent text across languages | GDPR Art. 12 transparency | EN strict; localized versions weaker | Medium |
| Cookie scanner result matches policy | Accountability | Scanner finds 40 cookies; policy lists 12 | Medium |

(Cross-border transfer disclosure → `legal-document-checklists.md` G-08 / P-11. Children's cookie handling → P-13. GPC / Do Not Sell honoring → C-01 / C-02. Generic cookie / external-transmission notice → P-09.)

## IAB TCF Review

If using TCF: register CMP with IAB; expose `tcfapi` / `__tcfapiLocator` correctly; pass TC string downstream to vendors; respect Global Vendor List (GVL) updates; emit the `disclosedVendors` segment; keep Purpose 1 consent-only; use the standard purpose wording without rewording it.

If not using TCF: cannot rely on TCF signals to demonstrate consent to ad-tech vendors. Either join TCF or use direct contractual consent flows.

## Jurisdictional Differences

| Jurisdiction | Model | Key rule | Enforcer |
|--------------|-------|----------|----------|
| EU (GDPR + ePrivacy) | Opt-in (prior consent) | Banner before non-necessary cookies; equal Accept/Reject | National DPAs (CNIL, Garante, AEPD, BfDI) |
| UK | Opt-in (UK GDPR + PECR) with statutory exemptions | As EU except the 2025 Act exemptions in the baseline table | ICO |
| Switzerland | Opt-in (revFADP, since Sep 2023) | Aligned with EU; transparency-first | FDPIC |
| California (CCPA/CPRA) | Opt-out for "sale/sharing" | "Do Not Sell or Share My Personal Information" link; honor GPC | CPPA, AG |
| Colorado / Connecticut / Virginia | Opt-out | UOOM (Universal Opt-Out Mechanism) honoring required (CO from Jul 2024) | State AG |
| Japan (APPI 2022 amendments) | Notice + cooperation request | "Personally referable info" rule for cookie-like data sent to third parties able to identify; notice/consent depending on scenario | PPC |
| Brazil (LGPD) | Opt-in for sensitive; legitimate interest possible for non-sensitive | Aligned with GDPR direction; ANPD guidance evolving | ANPD |

## Implementation Pattern: CMP / Banner UX

| Pattern | Description | When to use |
|---------|-------------|-------------|
| Two-layer banner | Layer 1: Accept All / Reject All / Manage. Layer 2: per-purpose toggles | Default for EU/UK |
| One-layer with toggles | All purposes visible upfront with toggles | High-trust B2B; low cookie count |
| Geo-routed banner | EU users see opt-in; US users see opt-out link | Multi-jurisdiction sites |
| Server-side gating | Cookies only set after server confirms consent record | High-risk verticals (health, finance) |
| TCF integrated | CMP emits TC string; vendors read before firing | Programmatic ad-tech sites |

UX rules: equal-weight buttons (color, size, position); no "Reject All" requiring more clicks than "Accept All"; no auto-dismissing banner that infers consent from inaction; persistent re-open control (footer link, floating icon).

## Anti-Patterns

- **Loading analytics before consent banner shows** — most common ePrivacy violation. GA4, Hotjar, Meta Pixel must be conditionally loaded after explicit consent. CNIL has fined repeatedly (Google EUR 150M, Facebook EUR 60M, Jan 2022).
- **"Reject All" hidden in second layer while "Accept All" is one click** — EDPB 03/2022 dark-pattern guidance plus CNIL sanctions explicitly target this asymmetry. Reject must be at first layer with equal prominence.
- **Cookie wall blocking content unless Accept** — EDPB 05/2020 cookie guidelines: a wall forcing accept to access content vitiates freely-given consent. Limited exceptions for value-equivalent paid alternatives ("pay or okay") remain contested (Garante, AustrianDPA decisions).
- **Stale or inaccurate cookie list** — running a scanner finds cookies absent from the policy. Accountability principle (GDPR Art. 5(2)) requires the policy to match reality. Re-scan on every deploy.
- **Ignoring GPC / Global Privacy Control signal in California / Colorado** — CCPA/CPRA AG opinions and CO UOOM rules require honoring GPC as opt-out of sale/sharing. Custom CMPs that drop the signal are non-compliant.
- **Same opt-in flow for EU and US-states** — wasteful at minimum, legally risky if it forces opt-in where opt-out is correct (US-states consumers expect to use site without banner) or skips opt-in for EU. Geo-route or use a CMP that handles per-region logic.

## Handoff

- **To Cloak**: implementation — CMP integration, conditional script loading, consent record store, GPC signal honoring, server-side gating. Send banner spec, cookie categorization, and per-jurisdiction logic.
- **Within Canon**: run `regulatory` when cookie controls need ISO 27701 / NIST Privacy Framework / SOC 2 mapping; preserve the legal-review finding IDs as evidence inputs.
- **To Canon `gdpr`**: codebase audit. Send banner spec and request runtime verification — does no analytics fire before consent? Are cookies in code matched to policy?
- **To Builder**: implementation tasks (banner component, settings center, withdraw flow, geo-routing, TCF API integration). Spec acceptance criteria from policy.
- **To Prose**: banner copy and policy plain-language rewrite. Microcopy must be unambiguous, jargon-free, and consistent across languages. Send draft text and target reading level.
- **To Scribe**: cookie inventory documentation and per-vendor data sheets for accountability records.
