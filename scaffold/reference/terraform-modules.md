# Terraform / OpenTofu Module Templates

Purpose: Use this file when you need Terraform / OpenTofu layout, module boundaries, backend configuration, or reusable AWS-first module patterns.

## Engine Selection

Both engines speak HCL and consume the same modules. The choice is license and feature set.

| Engine | License | Pick when |
|--------|---------|-----------|
| HashiCorp **Terraform** | Business Source License v1.1 (since Aug 2023) | Existing HCP Terraform / Sentinel investment |
| **OpenTofu** | MPL 2.0 | Greenfield project, client-side **state encryption** needed, or BSL is a procurement blocker |

- New projects default to **OpenTofu** unless the team is committed to HCP Terraform features. Existing Terraform projects migrate when state encryption or BSL avoidance becomes load-bearing.
- The two engines diverge in recent releases. Use one engine per state, and check a feature in the documentation of that engine and version. Ephemeral values need Terraform 1.10+ or OpenTofu 1.11+.
- Only the newest OpenTofu and Terraform minor lines get fixes. Read the current version at `https://github.com/opentofu/opentofu/releases` or `https://github.com/hashicorp/terraform/releases` before you write a constraint.

## Recommended Repository Layout

```text
modules/
  vpc/
  rds/
  ecs/
environments/
  dev/
  staging/
  prod/
```

## Module Design Rules

- Root module owns providers, backend, and environment wiring.
- Child modules own one responsibility only.
- Set `required_version` to the oldest version that has the features in use (`>= 1.11` for S3 native locking and ephemeral values on both engines).
- Pin providers with bounded constraints such as `~> 6.0`, and commit the lock file. Do not raise a provider major version as a side effect; AWS provider 6.x has its own upgrade guide.
- Validate user-facing variables.
- Expose only necessary outputs.
- Merge common tags/labels centrally.
- For OpenTofu, prefer **encrypted state** (see backend section) — leaving state unencrypted in S3 / GCS exposes IAM ARNs, secrets references, and resource metadata to whoever can read the bucket.

## Backend Patterns

| Backend | Use when | Notes |
|---------|----------|-------|
| S3 | AWS teams | server-side encryption, bucket versioning, and `use_lockfile = true` required |
| GCS | GCP teams | separate bucket prefix per environment |
| Azure Blob | Azure teams | isolate by container/key |
| HCP Terraform / Terraform Cloud | Already using HCP for runs, policy-as-code | BSL-licensed; Terraform only |

S3 native locking replaces the DynamoDB table; `dynamodb_table` is deprecated since Terraform 1.11. During a migration, set both until every client runs a version with native locking, then remove `dynamodb_table` (`https://developer.hashicorp.com/terraform/language/backend/s3`).

```hcl
terraform {
  backend "s3" {
    bucket       = "myproject-terraform-state"
    key          = "dev/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

### OpenTofu Client-Side State Encryption

OpenTofu (1.7+) ships native, configurable encryption of the state file itself, including remote state. This protects sensitive resource attributes when the storage backend (S3, GCS, Azure Blob) is compromised or misconfigured.

```hcl
terraform {
  encryption {
    # Key provider — AWS KMS / GCP KMS / raw key
    key_provider "aws_kms" "main" {
      kms_key_id = "alias/opentofu-state-key"
      key_spec   = "AES_256"
      region     = "ap-northeast-1"
    }

    # Encryption method
    method "aes_gcm" "main" {
      keys = key_provider.aws_kms.main
    }

    # Apply to local + remote state
    state    { method = method.aes_gcm.main }
    plan     { method = method.aes_gcm.main }
  }

  backend "s3" {
    bucket       = "myproject-tofu-state"
    key          = "dev/terraform.tfstate"
    region       = "ap-northeast-1"
    use_lockfile = true
  }
}
```

An existing project has unencrypted state, and OpenTofu refuses to read it once encryption is configured. Migrate in this order:

1. Back up the state and verify that the KMS key is recoverable.
2. Add `method "unencrypted" "migrate" {}` and reference it in a `fallback` block under `state` and `plan`.
3. Run `tofu init` and `tofu apply`; confirm that every state path is encrypted.
4. Remove the fallback and set `enforced = true`.

Never set `enforced = true` without a verified rollback for the encryption keys — losing the KMS key equals losing the state. Source: `https://opentofu.org/docs/language/state/encryption/`.

## Module Conventions

- Merge `Project`, `Environment`, and `ManagedBy` in one `common_tags` local.
- Validate `environment` against `["dev", "staging", "prod"]`.
- Every output has a description; mark secrets `sensitive`.
