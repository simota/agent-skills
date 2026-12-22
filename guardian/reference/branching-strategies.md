# Branching Strategies

Purpose: Choose the branch workflow that matches team size, release model, CI maturity, and feature-flag capability.

## Selection Guide

Use:
- `Trunk-Based` when CI/CD is mature, feature flags exist, and the team can keep branches short-lived.
- `GitHub Flow` when simplicity matters more than release-branch ceremony.
- `Git Flow` when you must support parallel versions or hotfixes with explicit release branches.

### Prerequisites for Trunk-Based

- strong CI/CD pipeline
- feature-flag infrastructure
- consistent code review culture
- reliable automated test coverage

Without these prerequisites, recommend `GitHub Flow`.

### When Git Flow Is Justified

- predictable, scheduled release cycles
- concurrent support of multiple released versions
- separate hotfix handling is operationally required

## Default

Build on short-lived feature branches (`1-2` days) and roll out in production with feature flags. Every flag needs a cleanup owner.

## Naming Guidance

Guardian's default branch naming remains:

```text
<type>/<short-kebab-description>
```

Alternative org-specific patterns can still be supported if they are already established:

```text
feature/<issue-id>-<short-description>
fix/<issue-id>-<short-description>
hotfix/<version>-<description>
release/<version>
chore/<description>
```

## Anti-Patterns

| Pattern | Risk | Safer default |
|---------|------|---------------|
| long-lived branches | conflict buildup and context drift | merge or rebase within `1-2` days when possible |
| direct commits to `main` in larger teams | bypassed review and quality gates | protect branches and require review |
| inconsistent naming (`feature/`, `feat/`, `f/`) | weak discoverability and automation | standardize and automate naming |
| abandoned stale branches | repository clutter | auto-delete after merge and alert on stale age |
| too many release branches | management overhead grows fast | keep only the minimum supported branches |
