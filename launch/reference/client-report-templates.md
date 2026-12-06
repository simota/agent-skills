# Client Report Templates

Purpose: Use these templates when Launch must generate client-facing Markdown, HTML, or PDF reports with effort estimates, timelines, and visual summaries.

## Contents

- Report structure
- Work-hour inputs
- Chart options
- Work-items table
- HTML/PDF packaging
- Command examples

## Work-Hour Inputs

Client reports may use:
- the implemented baseline estimation from `scripts/generate-report.js`
- optional refinement layers from `reference/effort-estimation.md`

Label the result as an estimate. The generator emits the baseline and its
assumed 70%–150% range; the range is not a statistical confidence interval.

## Client Report Structure

```markdown
# Work Report

**Project:** {project_name}
**Reporting Period:** {start_date} to {end_date}
**Report Date:** {report_date}
**Owner:** {author_name}

## Summary
- Merged PRs: {merged_count}
- Estimated Hours: {min_hours}–{max_hours}h (baseline {total_hours}h)
- Code Changes: +{additions} / -{deletions}

## Work Timeline
{timeline_chart}

## Daily Activity
{daily_activity_chart}

## Hours by Category
{category_breakdown_chart}

## Work Details
{work_items_table}

## Progress Summary
{progress_summary}
```

## Chart Options

| Chart | Best format | Use when |
|------|-------------|----------|
| Timeline | Mermaid `gantt` or ASCII timeline | Showing task periods and sequencing |
| Daily activity | Mermaid `xychart-beta` or ASCII bars | Showing effort over time |
| Category breakdown | Mermaid `pie` or table | Showing effort share by category |
| Progress | ASCII progress bars | PDF-safe summary view |

Use ASCII fallback when Mermaid rendering is unreliable in the target export path.

## Work-Items Table

Canonical table:

```markdown
| No. | Task | Category | Hours | Period | Status |
|:---:|------|:--------:|------:|--------|:------:|
| 1 | OAuth2 support | <span class="category-feat">🚀 feat</span> | 16.0h | 01/21-01/22 | <span class="status-complete">✅ Completed</span> |
```

For HTML/PDF export with `styles/report-style.css`, preserve these inline HTML spans so the stylesheet can apply category and status colors. CSS does not select cells by their text or emoji. For plain Markdown renderers that remove HTML, use the icon and label alone; the labels remain readable without color.

### Category icons

| Category | Icon | CSS class |
|----------|------|-----------|
| `feat` | `🚀` | `category-feat` |
| `fix` | `🐛` | `category-fix` |
| `refactor` | `🔧` | `category-refactor` |
| `docs` | `📝` | `category-docs` |
| `test` | `🧪` | `category-test` |
| `perf` | `⚡` | `category-perf` |
| `chore` | `📦` | None (default text color) |

### Status icons

| Status | Icon | CSS class |
|--------|------|-----------|
| Completed | `✅` | `status-complete` |
| In progress | `🔄` | `status-progress` |
| Under review | `👀` | `status-review` |
| Paused | `⏸️` | None (default text color) |
| Not started | `⬜` | None (default text color) |

For a decorative text divider, use explicit markup so its alignment and color are applied:

```html
<p class="report-divider" aria-hidden="true">━━━</p>
```

## HTML/PDF Packaging

Prefer repo assets before external tools:

| Need | Preferred asset or script |
|------|---------------------------|
| HTML report generation | `scripts/generate-report.js` |
| HTML template | `templates/client-report.html` |
| Report styling | `styles/report-style.css` |
| HTML -> PDF | `scripts/html-to-pdf.sh` |
| Puppeteer fallback | `scripts/puppeteer-pdf.js` |

The bundled HTML uses inline SVG and needs no JavaScript or network for its
charts. Custom templates control their own dependencies. Resolve script paths
from the installed skill directory; keep the working directory at the project
when using `gh` repository autodetection.

## Command Examples

```bash
LAUNCH_SKILL_DIR=/path/to/installed/launch

# Weekly client report
node "$LAUNCH_SKILL_DIR/scripts/generate-report.js" --days 7 --output report.html

# Saved gh PR export: no gh installation, authentication or network needed
node "$LAUNCH_SKILL_DIR/scripts/generate-report.js" --input prs.json \
  --repo owner/repo --as-of 2026-12-05T23:59:59Z --days 30 --output report.html

# Convert HTML to PDF
"$LAUNCH_SKILL_DIR/scripts/html-to-pdf.sh" report.html
```

For `--input`, supply the array from `gh pr list --json
number,title,author,createdAt,mergedAt,additions,deletions,changedFiles,labels,url`.
`--repo` identifies its source; `--as-of` sets the UTC cutoff instant (default:
now). The start is midnight N−1 days earlier. `--author` accepts an explicit
login; `@me` needs live authentication. `--json` emits data without HTML.
The report records supplied/selected counts; an export's completeness is
unverified. Live collection rejects more than 500 matching PRs.

Invalid or missing fields, duplicate numbers, unknown template placeholders
and input/output aliases fail before publication. A failed write preserves the
previous report. Fix the reported input or destination and rerun the same
command; do not substitute zero for missing metrics. Output symlinks are
rejected. Merged PRs alone do not supply a project-completion denominator.
If cleanup fails after publication, the command reports success with a warning
and names the temporary directory; the completed report is already available.

## Delivery Notes

- Keep the report readable for non-engineers.
- Prefer impact, progress, and risks over raw implementation detail.
- Do not expose private repository URLs, sensitive labels, or personal data.
- If the team uses AI coding assistants materially during the reporting window, add a one-line disclosure (e.g., "AI-assisted development was active during this period"). DORA 2025 shows AI shifts throughput and stability in opposite directions — clients reading the LOC and hours columns should know that context.
