# GitHub CLI Command Patterns

Purpose: Use these commands when Launch must fetch PR data safely, filter it precisely, or aggregate it into report-ready structures.

`gh` flags and JSON fields are model-known; confirm them with `gh <command> --help` on the installed version.

## Preflight Checks

Run these before any non-trivial collection:

```bash
gh auth status
gh repo view --json nameWithOwner
gh api rate_limit --jq '.resources.core.remaining'
```

Use `gh repo view -R owner/repo --json nameWithOwner` when the repository is not the current checkout.

## Core PR Fetch Pattern

```bash
gh pr list \
  --state all \
  --limit 100 \
  --json number,title,state,author,createdAt,updatedAt,mergedAt,additions,deletions,changedFiles,labels,url
```

Narrow with `--state merged`, `--author`, `--label`, `--base`, `-R owner/repo` or `--search`. `gh pr list` has no date-range flag: use `--search "merged:>=YYYY-MM-DD merged:<=YYYY-MM-DD"`, or filter the JSON with `jq`. macOS and Linux `date` differ (`date -v-7d` vs `date -d '7 days ago'`).

A result whose length equals `--limit` is truncated; raise the limit or split the period before aggregating.

## Size Buckets

Additions + deletions: XS `< 50`, S `< 200`, M `< 500`, L `< 1000`, XL otherwise.

## Release Notes Data

Use a tag range or release period, then classify titles with the category rules in `engineering-report-templates.md` § Category Detection Rules.

```bash
gh pr list \
  --state merged \
  --limit 200 \
  --search "merged:>=2026-01-01 merged:<=2026-01-31" \
  --json number,title,author,mergedAt,labels,url
```

## Rate-Limit Aware Execution

### Pre-check remaining quota

```bash
remaining="$(gh api rate_limit --jq '.resources.core.remaining' 2>/dev/null)"
reset="$(gh api rate_limit --jq '.resources.core.reset' 2>/dev/null)"
```

### Recommended behavior

| Remaining quota | Action |
|-----------------|--------|
| `>= 100` | Proceed normally |
| `< 100` | Warn and consider cache or smaller query |
| `0` | Wait for reset or return a partial/blocking report |

GitHub rate-limit constants (`docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api`, `docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api`):
- Primary: 5,000 REST req/hr per user; 5,000 GraphQL points/hr per user.
- Secondary: ≤100 concurrent requests (shared across REST + GraphQL); ≤900 REST points/min; ≤2,000 GraphQL points/min; ≤80 content-generating req/min; ≤500 content-generating req/hr.
- Pause ≥1s between mutative requests; use exponential backoff with jitter on secondary-limit errors.

For retries, backoff, health checks, and graceful degradation, read `github-report-error-handling.md`.

## Read-Only Boundary

Launch may read `gh attestation verify` / `download` results, `gh agent-task list`, and `gh pr view <num> --json reviews,reviewRequests`. It must remain read-only: never run `gh skill install/publish/update`, or any `gh pr edit --add-reviewer` flag — those mutate repository state.
