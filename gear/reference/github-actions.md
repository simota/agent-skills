# GitHub Actions Targets and Facts

CI targets, runner facts, scanning rules, and DORA alignment. Trigger, reuse, matrix, cache, and security design live in the matching `reference/gha-*.md`.

## Runner Facts

- **arm64 Linux/Windows runners GA** (2024-09-03). Free for public repos since 2025-01-16 (`ubuntu-24.04-arm` label). [Source: [arm64 runners GA](https://github.blog/changelog/2024-09-03-github-actions-arm64-linux-and-windows-runners-are-now-generally-available/); [Free for public repos](https://github.blog/changelog/2025-01-16-linux-arm64-hosted-runners-now-available-for-free-in-public-repositories-public-preview/)]
- **macOS M2 (arm64) larger runners GA**: use `macos-latest-xlarge`, `macos-15-xlarge`, or `macos-14-xlarge`. [Source: [GHA November 2025 releases](https://github.blog/changelog/2025-11-06-new-releases-for-github-actions-november-2025/)]
- **Node 20 is gone from runners** (2026-09-23); JavaScript actions run on Node 24 and the unsecure-version opt-out no longer works. Use `actions/cache` v5+, `actions/setup-node` v5+, and equivalents. Hosted ARM32 support ended 2026-12-08. [Source: [Node 20 removal](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/)]
- **Action allowlisting** (all plans): define exactly which actions and reusable workflows may run per repository. [Source: [Early Feb 2026 updates](https://github.blog/changelog/2026-02-05-github-actions-early-february-2026-updates/)]
- Reusable workflows support up to **10 nested levels** and **50 called workflows** per run.

---

## Security Scanning in CI

> **WARNING — trivy-action supply-chain incident (2026-03-19)**: A threat actor force-pushed malicious code into 76/77 version tags of `aquasecurity/trivy-action`. Always pin to a **full commit SHA** (not a mutable tag). Verify the SHA against the [security advisory](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) before use, and use a commit dated after 2026-04-09. The same pinning rule applies to `gitleaks/gitleaks-action`.

[Source: [Trivy supply chain incident advisory](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23); [GHA workflow security hardening post-incident](https://github.com/aquasecurity/trivy/discussions/10402)]

---

## CI Performance Targets

Canonical detail behind the Core Contract bullet in `SKILL.md`.

- **CI performance targets**: Aim for cache hit rate ≥ 80%, CI build time ≤ 5 min for incremental builds. Dependency caching reduces Node.js job times by 60–80%. Docker layer caching (`cache-from/cache-to: type=gha`) can turn a 5-min build into 30 seconds on cache hit. Use `fetch-depth: 1` for most CI builds — only the latest commit is needed, significantly reducing checkout time on large repos. Split lint, type-check, and test into separate parallel jobs for faster wall-clock time. Use `concurrency` groups to cancel stale PR runs — reduces wasted CI minutes by 30–40% for active PRs. Pin all third-party actions to full commit SHA (not mutable tags) to prevent supply chain compromise. Use OIDC (`permissions: id-token: write`) instead of static cloud credentials. Set explicit `permissions` at the job level (least privilege). **arm64 runners GA** (2024-09-03): use `ubuntu-24.04-arm` (free for public repos since 2025-01-16) or `macos-15-xlarge` (M2) for native arm64 builds — eliminates slow QEMU cross-compilation in most cases. [Source: [arm64 runners GA](https://github.blog/changelog/2024-09-03-github-actions-arm64-linux-and-windows-runners-are-now-generally-available/)]

## DORA Alignment

- **DORA alignment**: The 2025 DORA report replaced low/medium/high/elite clusters with seven archetypes (e.g., "The Harmonious High Achiever"), but the numeric thresholds remain useful benchmarks. Target change failure rate < 15% (top-tier: 0–2% — only 8.5% of orgs achieve this), lead time under 1 hour (only 9.4% achieve this), on-demand deployment (only 16.2% achieve this), MTTR < 1 hour. Track Rework Rate (5th DORA metric, introduced 2025) — measures post-deployment fixes that indicate quality issues; top-tier threshold < 2% (only 7.3% of teams achieve this). **AI amplification effect** (2025 DORA finding): AI adoption improves throughput but increases delivery instability — strong teams benefit, struggling teams see problems amplified. Factor this in when recommending AI-assisted CI/CD tooling.
