# APPI (Japan) Compliance Reference

Purpose: Implementation guidance for Japan's Act on the Protection of Personal Information (個人情報保護法, APPI). Covers the three-tier data taxonomy (個人情報 / 仮名加工情報 / 匿名加工情報), Article 28 cross-border transfer regime, Article 27(2) opt-out for third-party provision, PPC notification thresholds, 要配慮個人情報 (special-care PI) handling, and the 2026 amendment.

Article numbers follow the current consolidated Act. Older material that cites Art. 23 (opt-out) and Art. 24 (cross-border) uses the numbering from before the 2022 renumbering; Art. 23 is now 安全管理措置. Source: [PPC guideline (通則編)](https://www.ppc.go.jp/personalinfo/legal/guidelines_tsusoku/).

## Scope Boundary

- **cloak `appi`**: Japan-specific implementation (PPC reporting, three-tier taxonomy, Article 28 transfer, Article 27(2) opt-out filing, 要配慮個人情報 explicit consent).
- **cloak `gdpr` (sibling)**: EU regime — overlaps on consent and DSAR shape, diverges on retention philosophy and lawful basis. APPI uses "purpose of utilization" (利用目的), not GDPR's six bases.
- **cloak `ccpa` (sibling)**: California — opt-out by default. APPI is a hybrid: opt-in for sensitive, opt-in for third-party transfer (with Art. 27(2) opt-out exception), purpose-bound use otherwise.
- **cloak `pseudonymize` (sibling)**: techniques. `appi` consumes pseudonymization output and applies the 仮名加工情報 / 匿名加工情報 distinction to determine downstream obligations.
- **cloak `dpia` (sibling)**: APPI does not mandate DPIA but PPC strongly recommends for large-scale or special-care processing.
- **canon (elsewhere)**: standards-level audit. `appi` produces operational compliance code.
- **crypt (elsewhere)**: encryption design backing the "appropriate safety management" duty (Art. 23 安全管理措置).
- **canon (elsewhere)**: 個人情報保護方針 (Privacy Policy in Japanese), 利用目的の特定 wording, Tokushoho disclosures for EC.
- **canon[regulatory] (elsewhere)**: ISMS / Pマーク (Privacy Mark) certification mapping; APPI is law, Pマーク is voluntary certification.

## Workflow

```
DISCOVER  →  inventory 個人情報 / 個人データ / 保有個人データ
          →  flag 要配慮個人情報 (sensitive); identify cross-border processors

CLASSIFY  →  three-tier taxonomy: 個人情報 vs 仮名加工情報 vs 匿名加工情報
          →  determine 利用目的 (purpose of utilization) for each field set

MAP       →  domestic third-party transfers (Art. 27(2) opt-out filing path)
          →  cross-border transfers (Art. 28 — equivalent country list / SCC-equivalent / consent)

ASSESS    →  consent surface for 要配慮個人情報, breach-notification thresholds (1k records or sensitive),
          →  PPC reporting timeline (preliminary 3-5 days, final 30 / 60 days)

REMEDIATE →  consent UI for 要配慮; opt-out filing form for Art. 27(2);
          →  cross-border addendum templates; pseudonymization pipeline for 仮名加工情報 reuse;
          →  anonymization pipeline + deletion of intermediate keys for 匿名加工情報

VERIFY    →  PPC report channel tested, 利用目的変更 re-consent flow, retention auto-purge,
          →  third-party provision and receipt records kept (Art. 29 / 30)
```

## Three-Tier Data Taxonomy

| Tier | Japanese | Definition | Re-identification | Permitted Use | Disclosure Duty |
|------|----------|-----------|-------------------|---------------|-----------------|
| Personal Information | 個人情報 | Identifies a living individual (incl. by combination) | N/A | Within stated purpose | Full DSAR rights |
| Pseudonymized Information | 仮名加工情報 | Cannot identify individual without additional info | Possible with key | Internal analytics; no third-party transfer except processors | DSAR exempt internally |
| Anonymized Information | 匿名加工情報 | Cannot identify individual; cannot be restored | Impossible (key destroyed) | Free use incl. third-party | DSAR exempt |

**Critical distinction**: 仮名加工情報 retains the key (held separately, access-controlled); 匿名加工情報 destroys the key irreversibly. Cloak must verify operationally — many implementations claim 匿名 but retain reversible mappings, making them 仮名 in fact.

**仮名加工情報 standards** (PPC rules): remove direct identifiers, remove descriptions enabling identification, remove individual identification codes (My Number, biometric IDs).

**匿名加工情報 standards**: same as above plus mandatory technical evaluation that re-identification is infeasible; public disclosure of categories created (Art. 43).

## 要配慮個人情報 (Special-Care Personal Information)

| Category | Examples |
|----------|----------|
| Race | 人種 (excluding nationality and skin color alone) |
| Creed | 信条 — religious or political beliefs |
| Social status | 社会的身分 — birth-based class |
| Medical history | 病歴 |
| Criminal record | 犯罪の経歴 |
| Crime victim status | 犯罪被害事実 |
| Physical / mental disability | 心身の機能の障害 |
| Health checkup results | 健康診断等の結果 |
| Medical guidance / treatment | 医師等による指導・診療・調剤 |
| Arrest / search / seizure | 刑事手続が行われたこと |
| Juvenile protection record | 少年保護事件の手続が行われたこと |

Acquisition and third-party transfer require **explicit prior consent** — opt-out under Art. 27(2) is unavailable.

## Cross-Border Transfer (Article 28)

| Path | Requirement |
|------|-------------|
| Equivalent-protection country | EEA and UK currently designated; transfer treated as domestic |
| SCC-equivalent contract | Bind recipient to APPI-aligned standards |
| Subject's prior consent | Disclose recipient country, that country's privacy regime summary, and recipient's safeguards (post-2022 amendment requirement) |

**2022 amendment teeth**: consent-based path now requires the *substance* of the foreign regime to be disclosed — generic "we may transfer abroad" no longer suffices. PPC publishes country fact-sheets businesses can reference.

## Article 27(2) — Opt-Out for Third-Party Transfer

Domestic third-party transfer can use opt-out if all of the following are filed with PPC and disclosed to subjects:

| Item | Requirement |
|------|-------------|
| Categories of PI transferred | Specific list |
| Method of acquisition | Source description |
| Categories of recipients | Including geography |
| Method of transfer | Bulk, API, etc. |
| Subject's opt-out method | Functional channel |
| Date of opt-out filing | PPC submission date |

**Excluded** from opt-out path: 要配慮個人情報, illegally acquired PI, data acquired via opt-out from another business (no chain-opt-out).

## PPC Notification (Article 26)

Report when any of these has occurred or may have occurred ([PPC](https://www.ppc.go.jp/personalinfo/legal/leakAction/)):

| Trigger | Threshold | Final report |
|---------|-----------|----------|
| 要配慮個人情報 | Any record | 30 days |
| Risk of financial damage (card numbers, payment-capable credentials) | Any record | 30 days |
| Malicious act (insider or external) | Any record | **60 days** |
| Large scale | More than 1,000 individuals | 30 days |

The preliminary report (速報) is due within 3-5 days of discovery in every case.

Plus subject notification (or public announcement if individual notice infeasible). Cloak's `appi` recipe must wire both PPC API/form path AND subject-notification template.

## 2026 Amendment (Act No. 56 of 2026)

Promulgated 2026-07-17. Stronger criminal penalties and new offences for improper acquisition apply from **2027-01-17**. The other provisions apply from a date set by Cabinet Order, no later than **2028-07-17**.

| Change | Effect |
|--------|--------|
| Consent exceptions | Processing clearly necessary for contract performance or not contrary to the individual's intentions; third-party provision solely for statistical creation, subject to PPC rules, publication, and a ban on onward disclosure |
| Specified biometric personal information | Advance notice; suspension of use on request even without unlawful processing; opt-out provision prohibited |
| Children under 16 | Consent and notice in principle involve the legal representative; suspension and erasure rights without the usual preconditions |
| Administrative surcharge | Specified violation + consideration received + lack of reasonable care + significant harm + more than 1,000 individuals; amount corresponds to the consideration received |
| Opt-out provision | Verify the recipient's identity and purpose beforehand |
| Breach notice to individuals | May be replaced by alternative measures for low-risk breaches defined by PPC rules |

Cabinet Order and PPC rules set the calculation and thresholds. Re-check the PPC site before fixing a date in a plan. Source: [A&O Shearman, 2026](https://www.aoshearman.com/en/insights/ao-shearman-on-data/amendments-to-the-act-on-the-protection-of-personal-information-promulgated).

## Anti-Patterns

- **Calling pseudonymized data 匿名加工** — keeping the mapping table anywhere makes it 仮名加工情報 with all the duties (no third-party transfer, internal-use-only). Auditors check key-destruction logs.
- **Generic "may transfer abroad" notice** — post-2022, the foreign regime substance must be disclosed. Insufficient notice voids consent.
- **Treating health-checkup results as ordinary PI** — corporate wellness data is 要配慮個人情報. Explicit consent required even for HR processing.
- **Single 利用目的 declaration covering everything** — purpose must be specific enough to predict use. "For business purposes" fails Art. 17 specificity.
- **Skipping the Art. 27(2) PPC filing for opt-out third-party transfer** — without filing, the legal basis is consent, not opt-out. Most ad-tech vendors get this wrong.
- **No third-party provision records** — Art. 29 (provider) and Art. 30 (recipient) require them; take the retention period from the PPC 確認・記録義務 guideline.
- **Conflating APPI with PIPL or PIPA** — China's PIPL and Korea's PIPA share vocabulary but diverge on consent granularity, transfer regime, and breach thresholds. Don't reuse Chinese/Korean templates verbatim.
- **Assuming 匿名加工情報 lets you skip privacy notice** — Art. 43 requires public disclosure of categories of anonymized information created and method.
- **Manual PPC reporting** — a 3-5 day preliminary report implies operational readiness. Build the channel before the breach.

## Handoff

- **To Crypt**: encryption + key management for the 仮名加工情報 mapping table; key destruction protocol for 匿名加工情報 transition.
- **To Canon**: APPI ↔ ISO/IEC 27701 control mapping; Pマーク (JIS Q 15001) gap matrix when seeking certification.
- **To Canon**: 個人情報保護方針 (Privacy Policy) review in Japanese; 利用目的 specificity check; cross-border disclosure substance per 2022 standard.
- **To Canon[regulatory]**: ISMS scope alignment, Pマーク evidence package, audit trail design for PPC inspection.
- **To Builder**: PPC reporting endpoint, consent UI for 要配慮 categories, Art. 27(2) opt-out channel, transfer addendum signing flow.
- **To Schema**: tier annotations (`appi_tier: 個人 | 仮名 | 匿名`), 要配慮 flags, 利用目的 column-level metadata.
- **To Gateway**: cross-border-aware routing — block prohibited destinations at API edge.
