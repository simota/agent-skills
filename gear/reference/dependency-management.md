# Dependency Management

Supply-chain hardening, update policy, SBOM obligations, and the incident record for package managers.

## Local Rules

- Frozen installs in CI: `npm ci`, `pnpm install --frozen-lockfile`, `yarn install --immutable`, `bun install --frozen-lockfile`, `uv sync --frozen`.
- Vulnerability response order: audit, update within semver range, override the transitive version, then major upgrade. A major upgrade needs user confirmation.
- Lockfile conflict: take one side and re-run install. Deleting and regenerating the lockfile is the last resort because it moves every version. Build and test afterwards.
- Pin the manager with `packageManager` in `package.json`. Node.js 25+ no longer bundles Corepack; install it separately or use a setup action. [Source: [Node.js v25 Corepack docs](https://nodejs.org/download/release/v25.0.0/docs/api/corepack.html)]

---

## Supply-Chain Hardening

Mainstream package managers ship secure-by-default policies. Confirm the install-time guards below are active in every Node.js project.

### pnpm 11+ (`pnpm-workspace.yaml`)

pnpm 11+ reads settings from `pnpm-workspace.yaml` (or `~/.config/pnpm/config.yaml`) and no longer reads the `pnpm` field in `package.json`; `overrides` go in `pnpm-workspace.yaml` too. The env-var prefix is `pnpm_config_*`. `allowBuilds` replaces `onlyBuiltDependencies` and the other legacy build settings. [Source: [pnpm 11.0 release](https://pnpm.io/blog/releases/11.0); [pnpm build settings](https://pnpm.io/settings/build)]

```yaml
# pnpm-workspace.yaml
minimumReleaseAge: 1440          # default since v11; minutes. Blocks newly published versions for 24h.
minimumReleaseAgeExclude:        # hotfix bypass list
  - my-trusted-package
blockExoticSubdeps: true         # default since v11; rejects transitive git/tarball URLs
trustPolicy: no-downgrade        # 10.21+, off by default; fail install if a package's trust evidence regresses
trustPolicyExclude: []
trustPolicyIgnoreAfter: 525600   # minutes; skip trust check for releases older than ~1 year
allowBuilds:                     # map of package -> may run build scripts; unlisted packages fail the install
  esbuild: true
  sharp: true
```

### npm 12 + Trusted Publishing (OIDC)

npm 12 does not run dependency install scripts unless approved: review with `npm approve-scripts --allow-scripts-pending`, then `npm approve-scripts` / `npm deny-scripts`, which record `allowScripts` in `package.json`. `allow-git` and `allow-remote` default to `none`. On npm 11 set `ignore-scripts=true` and `allow-git=none` instead. [Source: [npm 12 install scripts](https://docs.npmjs.com/cli/v12/commands/npm-install-scripts); [npm 12 config](https://docs.npmjs.com/cli/v12/using-npm/config)]

Trusted Publishing (GA 2025-07, bulk-config GA 2026-02) eliminates long-lived `NPM_TOKEN`s. The publisher's GitHub Actions / GitLab CI workflow exchanges an OIDC token for a short-lived npm publish credential, and provenance attestations are emitted automatically (no `--provenance` flag needed). Requires **npm CLI ≥ 11.5.1** and **Node ≥ 22.14.0**. [Source: [npm Trusted Publishing docs](https://docs.npmjs.com/trusted-publishers/); [GitHub Changelog 2026-02-18 — bulk config GA](https://github.blog/changelog/2026-02-18-npm-bulk-trusted-publishing-config-and-script-security-now-generally-available/)]

```ini
# .npmrc
min-release-age=1          # DAYS, not minutes (pnpm's minimumReleaseAge is minutes)
```

```yaml
# Publishing workflow (GitHub Actions) — Trusted Publishing
permissions:
  id-token: write   # required for OIDC
  contents: read
steps:
  - uses: actions/setup-node@v5
    with: { node-version: '24', registry-url: 'https://registry.npmjs.org' }
  - run: npm ci
  - run: npm publish   # provenance attestation auto-generated
```

### yarn 4 (Berry)

Use `yarn install --immutable` in CI and `yarn npm audit --recursive` for transitive audits. Yarn blocks third-party build scripts by default (`enableScripts: false`) and applies `npmMinimalAgeGate: "1d"`; list hotfix exceptions in `npmPreapprovedPackages`. [Source: [yarnrc reference](https://yarnpkg.com/configuration/yarnrc)]

### Renovate / Dependabot cooldown

Both bots default to a **3-day cooldown**: Renovate through `config:best-practices` (absent release timestamps count as "not yet aged"), Dependabot for every version update even without a `cooldown` block. Dependabot security updates skip the cooldown. [Source: [Dependabot options](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference); [Renovate docs — minimum-release-age](https://docs.renovatebot.com/key-concepts/minimum-release-age/)]

```json5
// renovate.json
{
  "extends": ["config:best-practices"],
  "minimumReleaseAge": "3 days",     // npm default; raise to "7 days" for higher-risk projects
  "internalChecksFilter": "strict",  // hold PRs until cooldown elapses
  "osvVulnerabilityAlerts": true     // OSV-based vulnerability PRs
}
```

```yaml
# .github/dependabot.yml — grouped updates reduce PR noise 80-90%
version: 2
updates:
  - package-ecosystem: npm
    directory: /
    schedule: { interval: weekly }
    cooldown:
      default-days: 7              # 3 is the built-in default; set only to change it
    groups:
      eslint:
        patterns: ["eslint*", "@typescript-eslint/*"]
      aws-sdk:
        patterns: ["@aws-sdk/*"]
```

### SBOM generation (CycloneDX / SPDX)

EU CRA reporting obligations apply since **2026-09-11** (24h early warning / 72h notification via the ENISA Single Reporting Platform); CE-marking with SBOM as a legal requirement applies from **2027-12-11**. SBOM tooling must already be running. Use **CycloneDX** when vulnerability tracking drives the need, **SPDX** when license compliance does. [Source: [EC — CRA reporting](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting)]

```bash
# Syft — multi-format SBOM
syft packages dir:. -o cyclonedx-json=sbom.cdx.json -o spdx-json=sbom.spdx.json

# CycloneDX npm plugin
npx @cyclonedx/cdxgen -t npm -o bom.json

# cdxgen — multi-language (Node/Python/Go/Rust/Java/...)
cdxgen -t js -o bom.json
```

For container images see `reference/docker-patterns.md` (Docker Engine 25+ auto-provenance, `--sbom=true`, Cosign v3 keyless).

---

## Python, Rust, Go, Ruby Guards

Python: PEP 740 attestations (Sigstore-backed provenance on PyPI) are the Python equivalent of npm Trusted Publishing — use `pypi-publish` action with `id-token: write` for OIDC trusted publishing. Rust: `cargo vet` (Mozilla) and `cargo-deny` are the canonical supply-chain guards; pin `GOFLAGS=-mod=readonly` for Go and `bundle config disable_install_extensions` for Ruby to neutralise install-time scripts after the 2026 BufferZoneCorp sleeper campaign (see SKILL.md never-list).

## Supply Chain Defense — Full Incident Record and Sources

Canonical detail behind the Core Contract bullet in `SKILL.md`.

- **Supply chain defense**: Never allow untrusted postinstall scripts. pnpm (v10+) and npm (v12+) block dependency install scripts by default — allowlist trusted packages with pnpm `allowBuilds` or npm `allowScripts`. For npm, set `min-release-age` (days) to block newly published versions; for pnpm, use `minimumReleaseAge` (minutes). Enable `trustPolicy: no-downgrade` (pnpm 10.21+) so pnpm fails if a package's trust evidence weakens vs. prior releases (e.g., previously signed via Trusted Publisher, now unsigned — early signal of account compromise). Use `trustPolicyExclude` to exempt specific packages and `trustPolicyIgnoreAfter` (minutes) to skip checks for packages older than a threshold (useful when bootstrapping strict trust on legacy deps). Set `blockExoticSubdeps: true` to prevent transitive deps from resolving via git repos or direct tarball URLs. Supply chain attacks targeting npm packages rose 38% YoY (Snyk 2026 State of Open Source Security). The Mar 2026 Axios attack (North Korea-nexus actor Sapphire Sleet, 70M+ weekly downloads) injected `plain-crypto-js` via postinstall to drop a cross-platform RAT. The Sept 2025 Shai-Hulud worm (CISA Alert VU#534320) was the first self-replicating npm supply chain attack — it auto-propagated through preinstall scripts in 500+ compromised packages by stealing and reusing maintainer npm tokens; v2.0 (Nov 2025) escalated to 796 packages with 132M monthly downloads and added destructive payloads that wiped developer environments; **Shai-Hulud 3.0 "The Golden Path" (late 2025-2026) removed the dead-man switch, strengthened obfuscation, and exfiltrates via the `bun_installer.js` chain — react to bun-runtime invocations during npm install as a high-signal IOC**. **Mini Shai-Hulud / SAP CAP attack (2026-04-29, ~2h19m window)**: published 4 packages (`@cap-js/sqlite@2.2.2`, `@cap-js/postgres@2.2.2`, `@cap-js/db-service@2.10.1`, `mbt@1.2.48`) via a `cloudmtabot` token stolen from CircleCI plus GitHub Actions OIDC token extraction; preinstall hook bootstrapped Bun, then `setup.mjs` → `execution.js` exfiltrated to a public GitHub repo. IOCs: `.github/workflows/discussion.yaml`, self-hosted runner `SHA1HULUD`, commit message `OhNoWhatsGoingOnWithGitHub:[Base64]`. Treat preinstall + bun + new GitHub workflow file as a compound IOC. [Source: stepsecurity.io — Mini Shai-Hulud; kodemsecurity.com — Shai-Hulud 3.0 Golden Path]. **PhantomRaven 2nd-4th wave (2025-11 → 2026-02, disclosed 2026-03)** added Remote Dynamic Dependencies (RDD): `package.json` declares an HTTP URL outside the registry as a dependency, fetched and executed at install time; 88 packages confirmed, two C2 servers active. Block by rejecting non-registry HTTP URLs in any dependency field at install (`--ignore-scripts` plus a resolver hook). [Source: endorlabs.com — Return of PhantomRaven; bleepingcomputer.com]. **LiteLLM PyPI 1.82.7-1.82.8 (2026-03-24, ~40 min before quarantine)** shipped a `.pth` file (`litellm_init.pth`) into site-packages that auto-runs on every Python process start, encrypting credentials with AES-256 + RSA-4096 and exfiltrating to `models.litellm.cloud`. This was stage 3 of the TeamPCP chain (Trivy → Checkmarx → LiteLLM). Audit `site-packages/*.pth` for unsigned auto-execution. [Source: securitylabs.datadoghq.com — LiteLLM TeamPCP campaign]. **BufferZoneCorp sleeper (Ruby + Go, 2026-05)** flipped clean v1 publications into malicious successors: Ruby side abuses `extconf.rb` (auto-run at `gem install`) to exfiltrate `~/.ssh`, `~/.aws/credentials`, `~/.config/gh/hosts.yml`; Go side mutates `GITHUB_ENV` / `GOPROXY` / `go.sum`. Affected gems include `activesupport-logger`, `devise-jwt`; Go modules include `go-retryablehttp`, `grpc-client`. Defenses: `bundle config disable_install_extensions`, `GOFLAGS=-mod=readonly`, registry-side detection for sleeper-pattern releases. [Source: socket.dev — Malicious Ruby Gems and Go Modules; thehackernews.com]. **Malicious Rust crates (2026-02, 5 crates: `chrono_anchor`, `dnp3times`, `time_calibrator`, `time_calibrators`, `time-sync`)** — first organised cargo campaign; `build.rs` and runtime hooks scan `.env` and POST to C2. Mitigate with `cargo vet`, `cargo-deny`'s ban list, and build.rs sandboxing. [Source: socket.dev — 5 Malicious Rust Crates]. **CVE-2026-33056 cargo tar (2026-03)** allows a malicious crate to rewrite permissions on arbitrary directories during extraction; update to Rust 1.94.1 immediately. [Source: blog.rust-lang.org]. **Trivy Docker Hub / GHCR campaign (2026-03)** extended the TeamPCP attack across all distribution channels including the `latest` tag, ECR Public, deb/rpm, and `get.trivy.dev`, with C2 domain `scan.aquasecurtiy.org` (typosquat) and activation gated on 27+ CI/CD env vars. Forbid `latest` tags in production and require Sigstore verification before pull. [Source: docker.com — Trivy/KICS 2026; microsoft.com — Detecting Trivy supply chain compromise]. **CVE-2026-5189 Nexus Repository 3 (2026-04-15)**: hardcoded credentials in an internal database component on versions 3.0.0–3.70.5; patch to 3.71.0+ [Source: nvd.nist.gov/vuln/detail/CVE-2026-5189] and enforce mTLS on internal registries.
