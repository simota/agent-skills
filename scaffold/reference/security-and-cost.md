# Security And Environment Patterns

Purpose: Use this file when the task involves secrets, IAM, network controls, `.env` templates, or environment validation.

## Secrets Strategy

| Approach | Use when | Notes |
|----------|----------|-------|
| `.env` (gitignored) | Local development only | never commit |
| Cloud Secrets Manager | Staging and production | preferred for secrets |
| Parameter Store | Non-sensitive runtime config | lighter-weight option |
| Vault | Enterprise / multi-cloud | centralized secret lifecycle |

A secret that Terraform reads through a `data` source and passes to a resource is stored in state. Prefer provider-managed credentials (for example `manage_master_user_password` on RDS), or an ephemeral value with a write-only argument. Encrypt state in every case.

## IAM Least Privilege

- Scope actions and resources narrowly.
- Prefer roles or workload identity over long-lived keys.
- Separate service accounts/roles per workload.
- Enforce MFA or equivalent admin controls where applicable.

## Network Guardrails

- Prefer security-group-to-security-group rules over wide CIDR rules.
- Default outbound should be explicit where the platform allows it.
- Treat `0.0.0.0/0` as an exception requiring justification and policy review.

## Pre-Commit Hooks

Wire `terraform_fmt`, `terraform_validate`, and `terraform_tflint` (pre-commit-terraform), `checkov`, and `gitleaks`. Pin each `rev` to the current release tag, and run the same checks in CI because local hooks can be skipped.

## `.env.example` And Validation

- Commit `.env.example` with every variable the application reads. Use obvious placeholders for secrets (`REPLACE_WITH_SECURE_SECRET`), never a working value.
- Validate at startup with the project's schema library and fail fast. Require at least 32 characters for signing and session secrets, and check that URLs parse.
