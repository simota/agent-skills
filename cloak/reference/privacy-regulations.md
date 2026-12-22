# Privacy Regulations Reference

## Enforcement Snapshot

- EU AI Act: high-risk obligations (Annex III) bind on 2 Dec 2027 (deferred from 2 Aug 2026 by the Digital Omnibus on AI, in force 27 Jul 2026); the GDPR penalty regime applies *concurrently*. New penalty ceiling adds `€35M / 7%` of global turnover for prohibited practices, `€15M / 3%` for high-risk non-compliance. See `canon/reference/regulatory-gdpr-eu-ai-act.md` § EU AI Act Enforcement Timeline for the full timeline.
- US state laws are fragmented: treat "is this a CCPA-only project?" as obsolete framing. Any consumer-facing US product needs a state-by-state applicability matrix. Louisiana and Oklahoma take effect Jan 1 2027, Alabama May 1 2027 ([Holland & Knight, 2026-12](https://www.hklaw.com/en/insights/publications/2026/12/time-for-a-tune-up-2027-privacy-and-ai-law-changes)).
- Treat 72-hour breach notification and DPIA-before-launch as hard deadlines, not aspirational ones.

## GDPR (EU General Data Protection Regulation)

### Lawful Basis Decision Tree

```
Is there a contract with the data subject?
├─ Yes → Art. 6(1)(b) Contract
└─ No
   Is it required by law?
   ├─ Yes → Art. 6(1)(c) Legal obligation
   └─ No
      Is explicit consent obtained?
      ├─ Yes → Art. 6(1)(a) Consent
      └─ No
         Is there a legitimate interest that doesn't override data subject rights?
         ├─ Yes → Art. 6(1)(f) Legitimate interest (document LIA)
         └─ No → Processing not permitted
```

### Key Rights & Timelines

| Right | Article | Deadline | Implementation notes |
|-------|---------|----------|---------------------|
| Access | Art. 15 | 30 days | Return all personal data in machine-readable format |
| Rectification | Art. 16 | 30 days | Update inaccurate data; propagate to processors |
| Erasure | Art. 17 | 30 days | Delete + inform all processors; exceptions for legal holds |
| Portability | Art. 20 | 30 days | JSON/CSV export; only for consent/contract basis |
| Restriction | Art. 18 | 30 days | Flag and stop processing; retain data |
| Objection | Art. 21 | Immediate | Must stop unless compelling grounds; always for direct marketing |

### Special Category Data (Art. 9)

Processing prohibited unless:
- Explicit consent (Art. 9(2)(a))
- Employment/social security law (Art. 9(2)(b))
- Vital interests (Art. 9(2)(c))
- Health care (Art. 9(2)(h))
- Public health (Art. 9(2)(i))
- Archiving/research (Art. 9(2)(j))

### Breach Notification (Art. 33-34)

| Action | Deadline | Condition |
|--------|----------|-----------|
| Notify supervisory authority | 72 hours | Unless unlikely to result in risk |
| Notify data subjects | Without undue delay | If high risk to rights/freedoms |
| Document breach internally | Immediately | All breaches, regardless of severity |

### Cross-Border Transfers (Art. 44-49)

| Mechanism | Use when |
|-----------|----------|
| Adequacy decision | Destination country has EU adequacy (Japan, UK, Canada, etc.) |
| Standard Contractual Clauses (SCCs) | No adequacy; contractual safeguards with processor |
| Binding Corporate Rules (BCRs) | Intra-group transfers within multinational |
| Explicit consent | Last resort; must inform of risks |

### DPIA Required When (Art. 35)

- Automated decision-making with legal effects (profiling)
- Large-scale processing of special category data
- Systematic monitoring of public areas
- New technologies with likely high risk
- Large-scale processing of children's data

## CCPA / CPRA (California)

Rights, SLAs, SPI, and GPC → `ccpa-cpra.md`.

### Applicability Thresholds

CCPA applies if the business:
- Annual gross revenue above the CPI-adjusted threshold ($26.625M since Jan 1 2025; next adjustment January 2027), OR
- Buys/sells/shares PI of 100,000+ consumers/households, OR
- Derives 50%+ revenue from selling/sharing PI

## APPI (Japan — Act on the Protection of Personal Information)

Taxonomy, transfer paths, breach reporting, and the 2026 amendment → `appi-japan.md`.

### Key Requirements

| Requirement | Article | Notes |
|-------------|---------|-------|
| Specify purpose of use | Art. 17 | Must be as specific as possible |
| Consent for purpose change | Art. 18 | Unless reasonably related |
| Consent for sensitive data | Art. 20(2) | Always required for requiring-special-care data |
| Proper acquisition | Art. 20 | No deception or improper means |
| Accuracy & up-to-date | Art. 22 | Maintain accuracy to extent necessary |
| Security measures | Art. 23 | Organizational + technical safeguards |
| Third-party provision | Art. 27 | Consent required (with opt-out exceptions) |
| Cross-border transfer | Art. 28 | Equivalent protection or consent |
| Disclosure on request | Art. 33 | Without delay |
| Breach notification | Art. 26 | PPC: preliminary 3-5 days, final 30 / 60 days; plus the data subject |

## Regulation Comparison Matrix

| Feature | GDPR | CCPA/CPRA | APPI | EU AI Act (high-risk from 2027-12-02) |
|---------|------|-----------|------|----------------------|
| Opt-in vs Opt-out | Opt-in (consent first) | Opt-out (collect, allow opt-out) | Opt-in (consent for sensitive) | N/A: risk-tier based |
| Territorial scope | EU residents (worldwide) | CA residents (revenue threshold) | Japan residents + Japan-based operators | EU users (worldwide) |
| Max penalty | €20M or 4% global revenue | $2,663 per unintentional; $7,988 per intentional or minor-related violation | ¥100M or criminal penalties | €35M / 7% (prohibited), €15M / 3% (high-risk) |
| DPO required | Certain organizations | No | No (recommended) | Conformity assessor for high-risk |
| Children's age | <16 (member states may lower to 13) | <16 (COPPA <13) | <16 once the 2026 amendment applies | N/A |
| Breach notification | 72h to DPA | No fixed timeline (AG action) | 3-5 day preliminary report to PPC | High-risk system serious-incident reporting |

When a project triggers more than one regime, penalties apply concurrently: GDPR + EU AI Act on the same EU-user data flow can produce two ceilings, not one. Plan to the strictest applicable rule per regime.

## DPIA Template Structure

```markdown
# Data Protection Impact Assessment

## 1. Processing Description
- **Purpose:** [Why this processing exists]
- **Data categories:** [What PII is processed]
- **Data subjects:** [Whose data]
- **Recipients:** [Who receives data]
- **Retention:** [How long]
- **Cross-border:** [Transfer destinations]

## 2. Necessity & Proportionality
- Is the processing necessary for the stated purpose?
- Could the purpose be achieved with less data?
- Is the lawful basis appropriate?

## 3. Risk Assessment
| Risk | Likelihood | Impact | Score | Mitigation |
|------|-----------|--------|-------|-----------|
| Unauthorized access | [1-5] | [1-5] | [L×I] | [Action] |
| Data breach | [1-5] | [1-5] | [L×I] | [Action] |
| Function creep | [1-5] | [1-5] | [L×I] | [Action] |
| Re-identification | [1-5] | [1-5] | [L×I] | [Action] |

## 4. Measures & Safeguards
- [ ] Encryption at rest and in transit
- [ ] Access controls (role-based)
- [ ] Pseudonymization where possible
- [ ] Audit logging
- [ ] Retention automation
- [ ] DSAR process documented
- [ ] Breach response plan

## 5. Conclusion
- [ ] Residual risk acceptable
- [ ] DPO consulted (if applicable)
- [ ] Review date scheduled
```

## 2026 Regulatory Landscape (SKILL.md excerpt)

EU AI Act (Annex III high-risk obligations from 2 Dec 2027 after the Digital Omnibus deferral): High-risk AI systems processing personal data trigger both a Fundamental Rights Impact Assessment (FRIA, Art. 27) and a GDPR DPIA (Art. 35). Data governance requirements (Art. 10) mandate bias detection in training data, including processing special category data under strict conditions. Penalty tiers: up to €35M / 7% turnover (prohibited practices), €15M / 3% (high-risk violations).

US State Privacy Landscape: build the matrix per state; new effective dates are in the Enforcement Snapshot above. California's regulations require visible confirmation (e.g., "Opt-Out Request Honored") when a GPC signal is processed. California's Opt Me Out Act (AB 566) requires browsers to include built-in opt-out signal functionality from January 1, 2027.

HIPAA Security Rule (NPRM Jan 2025; final rule not issued — HHS target is July 2027, on the long-term agenda; the current rule stays enforceable): Proposed changes: encryption of ePHI at rest and in transit moves from "addressable" to required; MFA mandatory for all ePHI access; biannual vulnerability scans; annual penetration testing; 72-hour system restoration. Critical for HealthTech projects.

Frameworks: NIST Privacy Framework 1.1 (CSWP 40) for risk management structure (includes AI privacy risk guidance); ISO/IEC 27701 for Privacy Information Management System (PIMS); NIST SP 800-226 for evaluating differential privacy guarantees; LINDDUN for privacy-specific threat modeling.

CCPA Regulations: Risk assessments (selling/sharing PI, processing sensitive PI, ADMT for significant decisions, biometric processing) and cybersecurity audit obligations effective 2026-01-01. ADMT phasing: ADMT requirements for significant decisions (pre-use notice, opt-out rights, access to decision logic, human-review appeals) apply from 2027-01-01 — not 2026 [Source: cppa.ca.gov]. DELETE Request and Opt-out Platform (DROP) for centralized data broker deletion requests effective 2026-01-01. Enforcement: $2,663 per unintentional violation, $7,988 per intentional/minor-related violation; statutory damages $107–$799 per consumer per incident.
