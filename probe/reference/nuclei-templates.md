# Nuclei Templates

Purpose: Use this file when template-based DAST is appropriate, especially for fast checks, recurring exposures, and CI-integrated severity gates.

## Version Gate

- Run Nuclei **`>= 3.10.0`**. Earlier 3.x versions are affected by CVE-2026-76819 (arbitrary code execution through the Goja JavaScript engine) and CVE-2026-76802, CVE-2026-76804, CVE-2026-76805 (DAST code-signature bypass and expression re-evaluation). The last one is an incomplete fix of GHSA-jm34-66cf-qpvr from 3.8.0. Source: `https://github.com/projectdiscovery/nuclei/security/advisories`.
- CVE-2024-43405 (template signature-verification bypass) affects `> 3.0.0` and `< 3.3.2`. It is the reason why a signed digest alone is not proof of a safe template.
- Authenticated scanning reuses a shared `auth.yaml`. Treat per-host auth state as test data; never commit production credentials.

## Local Template Conventions

- Set `author: "probe-agent"`, an explicit `severity`, and at least one risk tag (`exposure`, `idor`, `jwt`, `rate-limit`, `misconfiguration`).
- Use the v3 `http:` key; `requests:` is the legacy alias.
- A template needs a matcher that identifies the vulnerable state, not only a status code. A template without matchers cannot produce a finding.
- `race_count` bursts are rate-limit tests and need the Ask First approval from `SKILL.md`.

## CI Gate

In a PR gate, scan the project-scoped template set only, with `-severity critical,high` and JSON export. Fail the job only on `critical`. Pin the Nuclei version and the template-repository commit; do not install `@latest`.

## Usage Rules

- Keep severity explicit: `critical`, `high`, `medium`, `low`, `info`.
- Prefer project-scoped templates over huge template packs in PR gates.
- Do not interpret a template hit as confirmed exploitability without validation.
- Pair Nuclei findings with Probe validation and, when needed, SARIF export.
- **Pin a verified Nuclei version** (`>= 3.10.0`) and pin the template-repo commit / tag. Re-pull and re-verify after each upstream advisory (`github.com/projectdiscovery/nuclei/security/advisories`).
- **Treat AI-generated / community templates as untrusted input** until manually reviewed — CVE-2024-43405 demonstrated a YAML/CR-injection bypass of `# digest:` signatures. Run new templates against an isolated test target first.
