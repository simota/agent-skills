# Regulatory Frameworks Reference

## SOC2 Trust Service Criteria

### Overview
SOC2 reports are issued by CPA firms under AICPA standards. Type I evaluates control design at a point in time; Type II evaluates operating effectiveness over a period (typically 6-12 months).
Current authoritative version: **2017 Trust Service Criteria with 2022 Revised Points of Focus** + **2018 Description Criteria with 2022 Revised Implementation Guidance** — verify at the AICPA source for a newer revision.
Sources: [AICPA SOC 2 overview](https://us.aicpa.org/interestareas/frc/assuranceadvisoryservices/aicpasoc2report.html) | [AICPA-CIMA SOC resources](https://www.aicpa-cima.com/resources/landing/system-and-organization-controls-soc-suite-of-services)

---

## PCI-DSS v4.0.1

**Active version since January 2025. PCI-DSS v4.0 retired December 31 2024; v3.2.1 retired March 31 2024 — assessments against either retired version are audit failures.**
Source: [PCI SSC Document Library](https://www.pcisecuritystandards.org/document_library/) | [PCI DSS v4.0.1 blog](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1)

CDE scoping, SAQ selection, and citation traps: `reference/pci-dss.md`.

### Future-Dated Requirements (mandatory since March 31 2025)
Key mandates enforced:
- **Req 6.4.3**: Payment page scripts — authorized inventory + integrity check required
- **Req 11.6.1**: Change-detection mechanism for payment page HTTP headers and scripts
- **Req 8.3.6**: Minimum 12-character passwords for all CDE user accounts
- **Req 8.4.2**: MFA for all non-console CDE access including third-party remote access
- **Req 12.3.1**: Targeted Risk Analysis (TRA) for flexible-frequency requirements

---

## HIPAA

The current rule keeps the required/addressable distinction (§164.306(d)). An addressable specification that is not implemented needs a documented rationale and an equivalent alternative where reasonable.

### HIPAA Security Rule NPRM — Proposed Changes (2025-2026)
NPRM published January 6 2025 in the Federal Register. Comment period closed March 7 2025 (~5,000 comments received). Not finalized as of 2026-10: the Spring 2026 regulatory agenda moved the target from May 2026 to July 2027 and reclassified it as a long-term action (agency timetables are not binding). The Trump administration has not withdrawn the NPRM. Factor proposed changes into readiness assessments now.

Key proposed changes:
- Eliminate required/addressable distinction — all safeguards become mandatory
- Mandate encryption at rest and in transit for all ePHI (no exceptions)
- Business associates must report security incidents to covered entities within 24 hours
- Mandatory technology asset inventory and network map (annual update)
- Vulnerability scanning every 6 months; penetration testing annually
- Anticipated compliance window: 60-day effective date + 180-day compliance period after final rule (~early 2028 if finalized July 2027)

Sources: [Federal Register NPRM (2025-01-06)](https://www.federalregister.gov/documents/2025/01/06/2024-30983/hipaa-security-rule-to-strengthen-the-cybersecurity-of-electronic-protected-health-information) | [HHS HIPAA Security Rule NPRM](https://www.hhs.gov/hipaa/for-professionals/security/hipaa-security-rule-nprm/index.html) | [Alston & Bird: Still on Track (Nov 2025)](https://www.alston.com/en/insights/publications/2025/11/hipaa-security-rule-overhaul)

### Business Associate Agreement (BAA)
- Required when sharing ePHI with third parties
- Must specify permitted uses, safeguards, breach reporting
- Cloud providers (AWS, GCP, Azure) offer BAA-eligible services
- Not all cloud services are BAA-eligible (verify per service)

---

## ISO 27001:2022

**ISO 27001:2013 certificates expired October 31 2025 — assessments against the 2013 version are audit failures.**
Sources: [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) | [ISO/IEC 27002:2022 (controls guidance)](https://www.iso.org/standard/75652.html)

---

## NIST Cybersecurity Framework (CSF) 2.0

Released February 26 2024. Functions, Tiers, Profiles, and audit mechanics: `reference/nist-csf.md`.
Source: [NIST CSF 2.0 Final](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) | [NIST announcement](https://www.nist.gov/news-events/news/2024/02/nist-releases-version-20-landmark-cybersecurity-framework)

---

## NIST SP 800-171 Rev. 3 (2024)

Finalized May 14 2024. Governs protection of Controlled Unclassified Information (CUI) in nonfederal systems.

**Do not assess a DoD contractor against Rev. 3 by default.** NIST superseded Rev. 2, but [DoD's class deviation](https://crowell.com/en/insights/client-alerts/miss-me-with-rev-3-says-dod-dod-issues-class-deviation-linking-dfars-7012-to-nist-sp-800-171-rev-2) keeps contractors under DFARS 252.204-7012 on Rev. 2 until rescinded. Read the revision from the contract clause and the deviation in force.
Source: [NIST SP 800-171r3 Final](https://csrc.nist.gov/pubs/sp/800/171/r3/final) | [NIST SP 800-171Ar3 (Assessment)](https://csrc.nist.gov/pubs/sp/800/171/a/r3/final)

---

## Per-Recipe Behavior Notes (SKILL.md excerpt)

- `soc2`: SOC2 Type I (design effectiveness) / Type II (operating effectiveness) assessment. Map all 5 Trust Service Criteria (Security, Availability, Processing Integrity, Confidentiality, Privacy) to every CC control.
- `pci`: PCI-DSS v4.0.1 all 12 requirements, CDE scope definition, SAQ/ROC preparation support. Assess against the latest version, including the 51 future-dated requirements (mandatory since March 2025).
- `hipaa`: Technical/administrative/physical safeguard assessment + ePHI handling patterns + BAA requirement check. Factor in NPRM readiness (all safeguards mandatory, encryption required, 24h reporting) — treat NPRM as planning baseline; final rule not published as of 2026-10.
- `iso27001`: ISO 27001:2022 Annex A 93 controls (4 themes) mapping + SoA draft generation. Always assess against the 2022 version since the 2013 version is invalid (since October 2025).
- `policy`: OPA/Rego policy authoring, Kyverno YAML policies, CI/CD compliance gate integration. All implementation is delegated to Builder.
- `gdpr`: GDPR + EU AI Act regulatory mapping at article level (Art. 5/6/7/13/14/15-22/25/32/33/34), DPIA triggers, ROPA template, lawful-basis selection, SCC/BCR transfer decision, DSAR workflow, and AI Act risk tiering (prohibited / high-risk / limited / minimal). For privacy-engineering implementation (consent SDK, PII scanner, pseudonymization code) use Cloak; for cryptographic key management under Art. 32 use Crypt; for breach detection rule authoring use Vigil.
- `audit`: Audit readiness orchestration — evidence tiering, evidence-room structure with chain-of-custody, AICPA-aligned sampling strategy, auditor interview prep, findings remediation tracking, and 48-hour drift flagging for continuous audit. For detection rule coverage that feeds CC7.2 / PCI Req 10 evidence use Vigil; for cryptographic evidence artifacts (KMS rotation logs, HSM attestations) use Crypt.
- `vendor`: Third-party vendor risk program — inventory sweep, critical/high/medium/low tier classification, DPA/BAA/SCC contract gating, SIG/CAIQ questionnaire handling, SOC 2 report review (scope, period, CUECs, exceptions, subservice organizations), tier-driven monitoring cadence, and subprocessor chain visibility. For processor/sub-processor privacy analysis under GDPR Art. 28 pair with Cloak; for validating vendor cryptographic claims use Crypt; for vendor SDK CVE scanning use Sentinel.
