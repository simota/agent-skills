# PCI-DSS v4.0.1 Reference

Purpose: Standards-citation-driven assessment against PCI-DSS v4.0.1, the active version since v4.0 retired on December 31, 2024. All future-dated requirements have been mandatory since March 31, 2025. Determines Cardholder Data Environment (CDE) scope, selects correct SAQ type or ROC path, evaluates the 12 Requirements, and routes remediation to specialist agents.

## Scope Boundary

- **canon `pci`**: standards-citation-driven assessment. Pin version "PCI-DSS v4.0.1", cite Requirement.Sub-requirement (e.g., `Req 3.5.1`, `Req 8.3.6`), evidence at `file:line`, scope-minimization analysis (tokenization, network segmentation).
- **canon regulatory recipes**: after scoping, Canon continues into audit trails, ROC/SAQ preparation, Policy-as-Code mapping, continuous-control specifications, and QSA coordination support.
- **cloak (elsewhere)**: privacy-by-design for cardholder PAN/CVV handling — masking, tokenization choice (FPE vs. vault), secure deletion. Overlaps with `Req 3` (Protect Stored Account Data).
- **sentinel (elsewhere)**: static scanning for hardcoded PAN, weak crypto (`Req 3.5`, `Req 6.2.4`), secret leakage.
- **probe (elsewhere)**: DAST and ASV scanning for `Req 11.3` (external/internal vulnerability scans, pentests).
- **crypt (elsewhere)**: cryptographic algorithm selection and key-management design for `Req 3.6`, `Req 3.7`.

## Workflow

```
SURVEY    →  determine cardholder data flow: where PAN enters, transits, rests, leaves
          →  pin "PCI-DSS v4.0.1" + merchant level (1-4) + acceptance channels

PLAN      →  scope CDE: in-scope vs. connected-to vs. out-of-scope systems
          →  select assessment path: SAQ (A/A-EP/B/B-IP/C/C-VT/D-Merchant/D-SP/P2PE) or ROC

ASSESS    →  evaluate 12 Requirements; flag Customized Approach where Defined Approach impractical
          →  every "Compliant" needs evidence; every "Not Applicable" needs documented rationale

VERIFY    →  AOC-ready summary, scope-reduction recommendations, Customized Approach worksheets

PRESENT   →  delegate: Cloak (tokenization/masking), Sentinel (PAN scan, weak crypto),
             Probe (Req 11 scans), Canon `audit` (ROC/SAQ readiness), Crypt (key management)
```

## Requirement Citation Traps

- MFA for all non-console CDE access is `Req 8.4.2`; `Req 8.3.6` is password length (12 characters, 8 only where the system cannot support 12).
- Audit-log retention (12 months, 3 months immediately available) is `Req 10.5.1`.
- Segmentation penetration testing is at least annual under `Req 11.4.5`; service providers test every six months under `Req 11.4.6`.
- Payment-page scripts are `Req 6.4.3`; change and tamper detection on payment pages is `Req 11.6.1`; targeted risk analysis is `Req 12.3.1`.

## SAQ Type Selection

Select from the merchant's acceptance channels against the eligibility criteria printed in each current SAQ; `D` is the default when none fits. Two traps decide most e-commerce cases:

- A merchant page that touches PAN through its own JavaScript is `A-EP`, not `A`.
- SAQ A r1 dropped `Req 6.4.3`, `Req 11.6.1`, and `Req 12.3.1` and instead requires the merchant to confirm that its site is not susceptible to script attacks that could affect its e-commerce system ([PCI SSC announcement](https://blog.pcisecuritystandards.org/important-updates-announced-for-merchants-validating-to-self-assessment-questionnaire-a), [FAQ 1588](https://www.pcisecuritystandards.org/faqs/1588/)). The requirements still apply to SAQ A-EP, SAQ D, and ROC assessments.

ROC (Report on Compliance) by QSA is required for: Level 1 merchants (>6M Visa/MC transactions/yr), all Service Providers Level 1, or where acquirer mandates.

## Scope Minimization Patterns

| Technique | Effect | Caveat |
|-----------|--------|--------|
| Tokenization (vault or FPE) | Removes PAN from systems → out of scope | Vault provider must be validated; tokens that can be detokenized stay in scope |
| Network segmentation | Isolates CDE from rest of network | Test at least annually (Req 11.4.5); service providers every six months (Req 11.4.6) |
| P2PE validated solution | Encrypts at swipe/dip → merchant sees only ciphertext | Only PCI-listed P2PE solutions qualify |
| Hosted payment pages (redirect/iframe) | Browser communicates with PSP, not merchant | Merchant page must not be in PAN path (else SAQ A-EP) |
| Outsourcing to PCI-DSS PSP | Shifts most controls to PSP | Merchant retains Req 12.8 oversight |

## Anti-Patterns

- Scope creep — assessing entire enterprise instead of CDE + connected-to systems. Inflates effort 5-10×.
- Scope shrinkage — declaring systems "out of scope" without segmentation testing. Default assumption: connected = in scope.
- Paper compliance — policy documents without operational evidence. Auditors reject "we have a policy" without log samples, config dumps, drill reports.
- Treating tokenization as automatic scope removal — if the vault is operated by the merchant or tokens are reversible without strong controls, scope persists.
- Audit-only thinking — annual ROC without continuous monitoring. Most breaches occur between audits; v4.0 emphasizes "business-as-usual" controls.
- Copy-paste compensating controls — each compensating control needs its own risk analysis and must meet original requirement intent. Reusing prior-year worksheets without re-justification fails QSA review.
- Assessing against Defined Approach when Customized Approach fits — wastes effort on impossible-to-meet prescriptive requirements when documented-objective approach is acceptable.

## Handoff

- **To Cloak**: PAN masking/tokenization design, secure deletion (`Req 3.2`, `Req 3.5`), data-flow diagrams.
- **To Sentinel**: hardcoded PAN scanning, weak crypto detection (`Req 3.5`, `Req 6.2.4`), secret leakage.
- **To Probe**: ASV external scans (`Req 11.3.2`), internal vuln scans (`Req 11.3.1`), pentest (`Req 11.4`).
- **To Crypt**: key-management design (`Req 3.6`, `Req 3.7`), TLS configuration (`Req 4.2`), HSM selection.
- **To Canon `audit` / `policy`**: ROC/SAQ preparation, Policy-as-Code design, AOC artifact storage, QSA coordination support, and TPSP register (`Req 12.8`).
- **To Builder**: technical remediation with Requirement-citation acceptance criteria.
