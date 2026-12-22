# Control Mapping Reference

## Framework-to-Code Mapping Patterns

### Mapping Process

1. **Identify requirement** -> specific framework section (e.g., PCI-DSS Req 3.5.1)
2. **Locate implementation** -> code, config, infrastructure, or process
3. **Assess status** -> Implemented / Partial / Missing / N/A
4. **Document evidence** -> file:line, config path, screenshot, or policy reference
5. **Assign owner** -> team or individual responsible for control operation

---

## Cross-Framework Control Alignment

Many controls satisfy multiple frameworks simultaneously:

| Control Area | SOC2 | PCI-DSS v4.0.1 | HIPAA | ISO 27001:2022 |
|-------------|------|-------------|-------|----------------|
| Access control | CC6.1-6.3 | Req 7, 8 | §164.312(a) | A.5.15, A.8.5 |
| Encryption at rest | CC6.7 | Req 3.5 | §164.312(a)(2)(iv) | A.8.24 |
| Encryption in transit | CC6.7 | Req 4.2 | §164.312(e)(1) | A.8.24 |
| Audit logging | CC7.2 | Req 10 | §164.312(b) | A.8.15, A.8.16 |
| Change management | CC8.1 | Req 6.5 | §164.308(a)(5)(ii)(C) | A.8.25, A.8.32 |
| Vulnerability management | CC7.1 | Req 6.3, 11 | §164.308(a)(1)(ii)(B) | A.8.8 |
| Incident response | CC7.3-7.5 | Req 12.10 | §164.308(a)(6) | A.5.24-5.28 |
| Risk assessment | CC3.1-3.4 | Req 12.3 | §164.308(a)(1)(ii)(A) | A.5.1, Clause 6 |
| Security awareness | CC1.4 | Req 12.6 | §164.308(a)(5) | A.6.3 |
| Data classification | CC6.7 | Req 3.2 | §164.308(a)(1)(ii)(A) | A.5.12, A.5.13 |

### Efficiency Tip
When implementing controls that span multiple frameworks, prioritize the strictest requirement. For example:
- **MFA**: PCI-DSS v4.0.1 Req 8.4.2 requires MFA for all CDE access (strictest) -> satisfies SOC2 CC6.1 and ISO 27001 A.8.5
- **Log retention**: PCI-DSS Req 10.5.1 requires 12 months (3 months immediately available) -> typically satisfies SOC2 and ISO 27001

---

## Control Assessment Template

```markdown
## Control Assessment: [Control ID]

**Framework:** [SOC2 CC6.1 / PCI-DSS Req 3.5.1 / etc.]
**Requirement:** [Description of what the control requires]
**Status:** [Implemented | Partial | Missing | N/A]

### Evidence
- **Location:** [file:line / config path / infrastructure component]
- **Description:** [What was observed]
- **Last verified:** [YYYY-MM-DD]

### Gaps (if Partial or Missing)
- [ ] Gap 1: [description]
- [ ] Gap 2: [description]

### Remediation
- **Priority:** [Critical | High | Medium | Low]
- **Owner:** [team/individual]
- **Implementation pattern:** [reference to code pattern]
- **Target date:** [YYYY-MM-DD]

### Cross-framework coverage
- Also satisfies: [list other framework requirements]
```
