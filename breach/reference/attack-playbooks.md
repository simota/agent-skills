# Attack Playbooks

**Purpose:** Structured attack playbooks for application, infrastructure, and supply chain domains.
**Read when:** Designing attack scenarios for non-AI systems.
**Scope:** Generic OWASP Top 10 (web/API/infrastructure). For AI/LLM attack frameworks (OWASP LLM Top 10, OWASP Agentic Top 10, MITRE ATLAS, NIST AI 100-2), see `ai-red-teaming.md`.

---

## OWASP Top 10 (2025) Attack Playbook

IDs follow OWASP Top 10:2025. The 2021 numbering differs (2021 A10 SSRF is folded into 2025 A01; 2021 A06 Vulnerable Components broadened into 2025 A03).

| # | Vulnerability | Attack Technique | Test Approach |
|---|--------------|------------------|---------------|
| A01 | Broken Access Control (incl. SSRF) | IDOR, forced browsing, privilege escalation, JWT manipulation, SSRF to internal services / cloud metadata | Enumerate resources with different auth levels; test horizontal/vertical access; test URL inputs for internal resource access |
| A02 | Security Misconfiguration | Default credentials, verbose errors, unnecessary features | Configuration audit against CIS benchmarks |
| A03 | Software Supply Chain Failures | Known CVEs in dependencies, outdated libraries, compromised packages / build pipeline | Dependency scanning, version checking, exploit verification, CI/CD audit |
| A04 | Cryptographic Failures | Weak algorithms, missing encryption, key exposure | Check TLS config, storage encryption, key management |
| A05 | Injection | SQLi, NoSQLi, Command injection, LDAP injection | Parameterized input testing with payloads across all input vectors |
| A06 | Insecure Design | Business logic flaws, missing rate limits, abuse cases | Threat model the design; test business logic edge cases |
| A07 | Authentication Failures | Credential stuffing, brute force, session fixation | Test auth flows, session management, password policies |
| A08 | Software or Data Integrity Failures | Insecure deserialization, unsigned updates | Test serialization, verify update integrity |
| A09 | Security Logging and Alerting Failures | Missing security logs, log injection, monitoring gaps | Verify critical events are logged and alerted; test log integrity |
| A10 | Mishandling of Exceptional Conditions | Fail-open error paths, unhandled exceptions leaking state, resource exhaustion on error | Force error paths (malformed input, timeouts, dependency failure); verify fail-closed behavior |

---

## Domain Coverage Checklist

The technique lists behind these frameworks are model-known. Every scenario set covers the rows that apply and names the ID it maps to.

| Domain | Framework | Often missed |
|--------|-----------|--------------|
| API | OWASP API Top 10:2023 (API1-API10) | API3 property-level authorization, API6 sensitive business flows, API9 shadow APIs, API10 trust in third-party responses |
| Infrastructure | MITRE ATT&CK Enterprise | Since v19 the former Defense Evasion tactic is split into Stealth (TA0005) and Defense Impairment (TA0112); map log tampering and EDR disabling to the latter |
| Cloud | CIS Benchmarks | Role chaining, instance metadata through SSRF, event-source poisoning for serverless |
| Containers | CIS Benchmarks | Privileged containers, unsigned images, registry write access |
| Supply chain | SLSA, SSDF | See `supply-chain-attack-design.md` |

---

## Purple Team Exercise Template

```markdown
## Purple Team Exercise: [Exercise Name]

### Objective
[What security control or detection capability is being validated]

### Scenario
- **Threat Actor Profile:** [Nation-state / Criminal / Insider / Opportunistic]
- **ATT&CK Techniques:** [T-IDs]
- **Target:** [System/component]

### Red Team Actions
| Step | Action | ATT&CK ID | Expected Blue Detection |
|------|--------|-----------|------------------------|
| 1 | [Red action] | [T-ID] | [What blue should see] |
| 2 | [Red action] | [T-ID] | [What blue should see] |

### Blue Team Validation
| Detection Rule | Triggered? | Time to Detect | SIEM Query |
|---------------|-----------|----------------|------------|
| [Rule name] | Yes/No | [Duration] | [Query] |

### Results
- Detection rate: [X/Y actions detected]
- Mean time to detect: [Duration]
- Gaps identified: [List]

### Improvements
- [New detection rules to add]
- [SIEM queries to tune]
- [Playbook updates needed]
```
