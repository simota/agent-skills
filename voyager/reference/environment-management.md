# E2E Environment Management

Purpose: Use this file when Voyager must stand up, seed, or parameterize the environments used by E2E suites.

## Agent Boundary

| Responsibility | Voyager | Gear | Scaffold |
|----------------|---------|------|----------|
| **E2E-specific Docker Compose** | ✅ Primary | | |
| **Test DB seeding** | ✅ Primary | | |
| **Dynamic preview environments** | ✅ E2E config | | |
| **CI/CD pipeline (general)** | | ✅ Primary | |
| **Docker infrastructure (general)** | | ✅ Primary | |
| **IaC / cloud provisioning** | | | ✅ Primary |
| **Dev environment setup** | | | ✅ Primary |

## Environment Choice

| Factor | Local Only | Docker Compose | Full CI |
|--------|-----------|----------------|---------|
| **DB** | SQLite / dev DB | PostgreSQL container | same engine as production |
| **External services** | Mock with MSW | Real in containers | Real or mocked |
| **Use when** | Prototyping, learning | Team development | Production pipeline |

## Data Isolation Strategy

| Strategy | Isolation | Use When |
|----------|-----------|----------|
| **Unique prefixes** | Medium | Default; parallel-friendly |
| **Per-worker or per-test DB** | Perfect | Critical financial tests |
| **Truncate + reseed** | High | Suite-level reset, serial suites |

Transaction rollback does not isolate browser E2E tests: the application uses its own connections and never sees the test's open transaction.

## Rules

- **Destructive reset guard.** Before a reset, truncate, or `migrate reset`, check that the URL is the test database (`TEST_DATABASE_URL`, a test host, and a test database name). Stop when the check fails. Never fall back to `DATABASE_URL`.
- Wait on service health checks (`docker compose up --wait`), not on a fixed sleep.
- Resolve `baseURL` in this order: PR preview URL, staging URL, local URL. Never default to production.
- Preview E2E: trigger on a successful deployment status, and pass the deployment URL and protection-bypass secret from CI secrets.
- Keep test credentials in CI secrets and in an ignored local file. Commit only an example file with placeholders. Use provider test keys only.
- Capture mail with a local catcher (Mailpit or the project's existing one). Poll its API for the message with a timeout, then extract the OTP or link.
- For Stripe Elements, use the provider's test cards and frame locators. Do not automate a live-mode checkout.
