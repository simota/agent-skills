# Docker Patterns

Base-image choice, build caching, scanning, and runtime hardening for containers.

## Local Rules

- Multi-stage build: dependencies, build, runtime. The runtime stage copies only what it runs and uses a non-root `USER`.
- Pin every `FROM` by digest so a hijacked tag cannot replace the base layer.
- Node base: 24 (LTS, EOL 2028-04) or 26 (Active LTS since 2026-10). 22 reaches EOL 2027-04; 20 is EOL. [Source: [Node.js release schedule](https://github.com/nodejs/Release)]
- Node 25+ images have no bundled Corepack; install the package manager explicitly.
- `.dockerignore` must exclude `.git`, `.env*`, `node_modules`, and build output.
- Compose files are `compose.yaml` with no `version:` key, run as `docker compose`. Gate dependents with `depends_on.condition: service_healthy`.

---

## Distroless / Hardened Base Images (Minimal Attack Surface)

Three production-grade hardened-base families:

| Family | Origin | License | Provenance |
|--------|--------|---------|-----------|
| Google Distroless | Google | Apache-2.0 | Container Image v1 |
| Chainguard Images (Wolfi) | Chainguard | Apache-2.0 (free public catalog; FIPS / extended-LTS = paid) | SLSA L2, Sigstore-signed, nightly rebuilds |
| Docker Hardened Images (DHI) | Docker | Apache-2.0 (1,000+ images **open-sourced 2025-12-17**) | SLSA L3 provenance, full SBOM, signed |

DHI claims up to 95% CVE reduction vs community images; Wolfi → DHI migration is straightforward because DHI ships an Alpine-like variant. [Source: [Docker — Hardened Images for Everyone](https://www.docker.com/blog/docker-hardened-images-for-every-developer/); [Chainguard vs Docker comparison](https://www.chainguard.dev/compare/chainguard-vs-docker)]

---

## BuildKit Optimizations

### Cache backends (Buildx)

Pick by environment, not by habit:

| Backend | Use when | Notes |
|---------|----------|-------|
| `type=registry` | Default for multi-runner CI / production | Stores cache as a separate image; works anywhere a registry is reachable. |
| `type=gha` (v2) | GitHub-hosted runners | Buildx 0.21+ reads the v2 endpoint from env; **requires BuildKit ≥ 0.20**. |
| `type=s3` / `type=azblob` | Self-hosted CI on AWS/Azure | Cheap blob storage, OIDC-auth supported. |
| `type=local` | Single dev machine | Not portable. |

`mode=max` caches every intermediate layer (best hit-rate, larger storage); `mode=min` (default) caches only what is exported. For incremental builds the difference between a cache miss and `mode=max` hit is routinely 5 min → 30 s. [Source: [Buildx cache backends](https://docs.docker.com/build/cache/backends/)]

```bash
docker buildx build \
  --cache-from type=registry,ref=ghcr.io/org/app:buildcache \
  --cache-to   type=registry,ref=ghcr.io/org/app:buildcache,mode=max \
  --sbom=true --provenance=mode=max \
  -t ghcr.io/org/app:$(git rev-parse --short HEAD) --push .
```

---

## Docker Security Scanning

Reference scanners:

| Tool | Strengths | Caveats |
|------|-----------|---------|
| Docker Scout | First-party UX, policy gates, SBOM | Tied to Docker ecosystem |
| **Syft + Grype** (Anchore) | Modular: Syft generates SBOM once, Grype rescans on each CVE DB update. ~30-40% faster vulnerability-only scans | Grype is vulnerability-only (no IaC/secret/license scanning) |
| Trivy | All-in-one (CVE, misconfig, secret, license, IaC, K8s) | The Trivy distribution channels were compromised in the 2026-03 TeamPCP campaign — verify the binary via `cosign verify` against the signed release and audit `scan.aquasecurtiy.org` (typosquat C2) before reintroducing |

[Source: [Trivy vs Grype 2026](https://appsecsanta.com/sca-tools/trivy-vs-grype); [SBOM generation tools compared](https://sbomify.com/2026/01/26/sbom-generation-tools-comparison/)]

```bash
# Docker Scout (CVE scan)
docker scout cves myimage:latest --only-severity critical,high

# Generate SBOM via Scout
docker scout sbom myimage:latest --format spdx-json > sbom.json

# Syft + Grype (modular alternative)
syft myimage:latest -o cyclonedx-json=sbom.cdx.json
grype sbom:sbom.cdx.json --fail-on high

# Cosign v3 keyless verify (Fulcio + Rekor v2)
cosign verify ghcr.io/org/app@sha256:<digest> \
  --certificate-identity-regexp "^https://github\.com/org/app/.+" \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

```yaml
# CI integration — pin actions to commit SHA, not @v1
- uses: docker/scout-action@<sha>   # was @v1
  with:
    command: cves
    image: ${{ env.IMAGE }}
    only-severities: critical,high
    exit-code: true
```

---

## Compose Bridge (Compose → Kubernetes)

`docker compose bridge convert` (Docker Desktop 4.43+) turns `compose.yaml` into Kubernetes manifests, including NetworkPolicies, PVCs, and Secrets. Use it for local prod-parity testing only: the default PVCs use the `hostpath` storage class. Hand-tuned manifests go to `reference/kubernetes-config.md`. [Source: [Compose Bridge usage](https://docs.docker.com/compose/bridge/usage/)]

```bash
# One-shot conversion
docker compose -f compose.yaml bridge convert -o ./k8s/
```

---

## Container Runtime Hardening

Combine with the Dockerfile patterns above. Runtime flags belong in compose / orchestrator config, not the Dockerfile.

```yaml
# compose.yaml — hardened runtime
services:
  app:
    image: ghcr.io/org/app@sha256:<digest>
    read_only: true
    tmpfs:
      - /tmp:size=64m
    cap_drop: [ALL]
    cap_add: [NET_BIND_SERVICE]   # only add back what you need
    security_opt:
      - no-new-privileges:true
      - seccomp=./seccomp-profile.json
    user: "1001:1001"
    pids_limit: 200
    ulimits:
      nofile: { soft: 1024, hard: 2048 }
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:3000/health"]
      interval: 30s
      timeout: 3s
      retries: 3
      start_period: 10s
```

---

## Container Hardening — Full Rationale, Signing, and Compliance Timeline

Canonical detail behind the Core Contract bullet in `SKILL.md`.

- **Container hardening**: Always use non-root USER, pin base images by digest (not tag), prefer distroless/Chainguard/Docker Hardened Images (DHI, open-sourced December 2025 — 1,000+ pre-hardened images and Helm charts). DHI reduces vulnerabilities by up to 95% vs. community images. Chainguard Images include SLSA Build Level 2 provenance attestations, Sigstore cryptographic signatures, and are rebuilt nightly from source with automated CVE patching. Drop all capabilities (`--cap-drop=ALL`) and add back only what's needed. Set `--security-opt=no-new-privileges` to prevent privilege escalation. Use read-only root filesystem (`--read-only`) where possible. Generate SBOM and provenance attestations tied to image digest for every production image — Docker Engine 25+ automatically generates provenance attestations (`mode=min`) on every `docker buildx build`; add `--sbom=true` for a full software bill of materials. **Sign production images with Cosign v3 keyless** (Sigstore Fulcio + Rekor v2 + Timestamp Authority) — Cosign v3 mandates TSA-signed timestamps and emits the standardised OCI 1.1 referrers bundle format; Rekor v2 GA migrated to a Trillian-Tessera tile-based transparency log with Witness append-only guarantees and higher QPS. Verify at deploy with `cosign verify --certificate-identity=<identity> --certificate-oidc-issuer=<issuer>`. Integrate Cosign verification into Kubernetes admission controllers (Kyverno 1.13+ exposes a native `SigstoreBundle` verification type that consumes GitHub Artifact Attestations directly) to block unsigned images from running. [Source: blog.sigstore.dev — Cosign v3, Rekor v2 GA; main.kyverno.io — 1.13 release]. **EU Cyber Resilience Act (CRA) — two-stage timeline**: (1) **2026-09-11** — vulnerability reporting and incident notification obligations are in effect (24h Early warning + 72h Full notification via the ENISA Single Reporting Platform). (2) **2027-12-11** — main obligations apply: SBOM (CycloneDX or SPDX, machine-readable), lifecycle security, technical documentation, and CE marking. SBOM as a *legal requirement* is the 2027 deadline; however an SBOM and vulnerability management process must already be operational to meet the reporting obligations. [Source: digital-strategy.ec.europa.eu — CRA Reporting; keysight.com — One-Year Countdown]. Adopt **SLSA v1.2** as the spec target (approved 2025-11-24; v1.0/v1.1 are superseded; adds the Source Track). [Source: slsa.dev/spec/v1.2/whats-new]. In 2025, container security incidents rose 47% YoY — 32% from vulnerable base images, 28% from running as root.
