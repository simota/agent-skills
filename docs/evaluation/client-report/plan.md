# Client report evaluation — preregistered plan

Registered before implementation on 2026-12-06 (Asia/Tokyo).
Baseline: `5fcfbcd96584c6cb6de252342b85859d7bca95b3`.

## Scope and authority

The editable source is this GitHub repository. Global packages are the 90
top-level skill directories; the three local packages are canonical in
`.claude/skills` and mirrored in `.agents/skills`. `make link-*` installs
per-package symlinks, not generated copies. No real user/global installation,
main branch, unrelated skill, permission, or superior instruction is changed.
The working checkout was clean when acquired. Test-created temporary paths
are not user changes and must be cleaned by the tests which created them.

Inventory all 93 packages; prioritize `launch` client reporting because it is
the only global package with standalone executable scripts and because actual
failures are reproducible in its normal generation entry point. Other recipes,
names, descriptions and routing stay fixed. Shared check/installer findings
outside this scope are recorded separately, not silently called fixed.

## Observed baseline and causal hypotheses

1. Generated HTML requires remote Chart.js. With no Chart global, executing
   its inline script fails (`ReferenceError`); charts cannot render offline.
2. A simulated ENOSPC after a partial write destroys an existing report, even
   though the command exits nonzero. Publication is not transactional.
3. Missing/negative/string statistics and duplicate PRs yield successful,
   misleading aggregation. Validation is absent before arithmetic.
4. The skill requires effort ranges but the generator emits only a point
   estimate; it calls merged-PR count project/task completion (100%).
5. Saved PR exports have no direct CLI input; generation requires `gh` and
   authentication even when all input data are already available.

These are asset-level observations, not measured model failures. A stub `gh`,
a Node VM and injected filesystem faults are explicitly distinguished from
live GitHub or real browser tests. Normal GitHub responses are typed; malformed
input becomes especially relevant to the proposed saved-export entry point.

## Goal, minimum adoption bar, falsification

Goal: complete client reporting from saved PR evidence without network/model
credentials, with offline visualizations, truthful ranges/progress semantics,
validated data and preservation of inputs/previous output on failure; retain
the existing live `gh` path, escaping, calendar and category capabilities.

Mechanical milestone: every declared failure family above eliminated in the
development and independently authored acceptance probes; all existing checks
pass, no swallowed invalid input and no source/output destruction. At most 2x
baseline median CLI time on compatible generation tasks, and <=2 seconds per
500-record offline task on this host (report all samples, not a best run).
No extra runtime package or network request for offline HTML generation.

Full adoption requires fresh isolated model trials in addition to that
milestone: B's task-completion rate improves by >=20 percentage points over A,
B scores >=90/100 per important task (median of three), no important-task
median drops, no critical violation, and no selection regression. If A already
meets the task, require equal quality and >=30% lower observed skill exposure
or tool count instead. B must demonstrate value over C; if C is equally good
and no more costly, do not claim the package is necessary. Model wall time and
input tokens may increase by at most 25% for a quality gain. Missing telemetry
does not satisfy these gates.

Falsify the candidate if charts need external code, generated totals disagree
with records, ranges obscure that they are uncalibrated assumptions, a failed
run destroys existing data, valid old workflows fail, or a held-out task fails.
This larger goal is not replaced by passing deterministic regression tests.

## Public task contract

`node scripts/generate-report.js --input prs.json --repo owner/repo
--as-of <UTC ISO instant> --days N --output report.html` generates from a `gh
pr list --json`-shaped array without calling `gh`. `--json` emits JSON only.
`--input` omitted retains live read-only collection. N is 1..36600; the UTC
calendar window includes the as-of day. As-of is a reporting cutoff, not a
claim that file acquisition happened then. Source records and selected counts
are exposed. The report cannot prove completeness of a user-supplied export.

Records have a unique positive integer `number`, string `title`, `author`
object with string `login` or null, valid UTC `createdAt`/`mergedAt`, nonnegative
safe-integer `additions`/`deletions`/`changedFiles`, `labels` array of objects
with string `name`, and string `url`. Reject missing/invalid records before
publishing, including out-of-period corrupt records; filter valid records by
period/author. Reject arithmetic overflow instead of printing rounded fiction.
The preserved point estimate is max(0.5, lines/100 + files*.25), rounded to
0.5h. Display 70%..150% as an assumed range, never a confidence interval,
actual effort, billing, or individual productivity. Project completion is
unknown from merged PRs alone. Inputs/templates must not be output aliases;
reject output symlinks. Escape text once. Retain custom-template placeholders
where compatible; unknown placeholders fail instead of shipping unfinished HTML.

## Design and preregistered execution budget

Development: <=3 implementation rounds, using explicit failure fixtures,
generated combinations (fixed seed 20261206), and existing tests. Freeze exact
package hashes before acceptance. An independent author receives only the
public contract, no implementation, desired comparison, or failure diagnosis.
Keep their probes unread by the implementer until the freeze. Run both frozen
packages against the same probes after grader self-tests. This is independent
probe authorship, not a claim of a separate secure evaluation service.

Mechanical comparison: 3 clean-process repetitions per task/package, ordering
shuffled with seed 20261206; cap 20s per subprocess. Compatible tasks are run
through both versions; unsupported new interfaces are failures, not exclusions.
Invalid input is successful only if rejected without damage. Record all
commands, exit codes, stdout/stderr, elapsed seconds, file hashes and gates.
Score 100 for all public requirements met, otherwise 0; do not average away
critical integrity failures. Report per-task medians and min/max, plus total
complete tasks. Generated property cases are diagnostic, not independent model
trials. No repeated held-out tuning: a failure after disclosure means pending
or withdrawal and requires a newly independent set for the next candidate.

Model comparison when an authenticated isolated runner is available:

| Condition | Package |
| --- | --- |
| A | Exact baseline skill package and unchanged surrounding catalog |
| B | Frozen candidate package and same surrounding catalog |
| C | No launch skill, scripts, references, indexes, histories or caches |

Selection requests cover offline client report, routine release planning,
PDF-only conversion, application debugging, productivity ranking and generic
data summaries; include neighboring skills in the usual catalog. Execution
tasks cover supplied weekly export, an empty window, recovery after output
failure, and invalid/incomplete data. At least one held-out task family must
be independently authored after freeze without copying these fixtures.
Each request/condition gets 3 fresh sessions, random order (same fixed seed),
identical model/settings/tools/budgets. Execution-only tasks force the package;
end-to-end tasks do not. No parent improvement conversation, answer keys or
other conditions are exposed. Graders see shuffled anonymous artifacts and
the public requirements, score before condition reveal. Maximum 10 minutes,
100 tool calls and 30,000 input tokens per model trial; timeout/failure counts
as failure. Provider outage before model output may be retried once, retaining
the invalid original. Missing output/usage is missing, never zero.

Text ablation holds executable assets fixed and compares full, minimum-entry
and no-target-body variants with 3 repetitions. The larger text must add >=2
points in mean task medians with no important-task decline; ties choose less
text. Compare meaningful entry/decision blocks separately if any text is kept
on the basis of this experiment. Asset fixes do not prove prose value.

## Measurement and current infrastructure limit

Separate file bytes, exposed characters/bytes, tokenizer counts, input tokens,
tool count, repeated reads and wall time. Metadata shown, body injected,
explicit reads, snippets, available-but-unobserved and unobservable are
different exposure states. No tokenizer is installed; do not call bytes tokens.

`codex` is present but `codex login status` reports Not logged in. No model API
credentials are configured. Collaboration sessions share filesystem/tools;
forking the conversation alone cannot enforce cross-condition exclusion.
Chromium's launcher exists but its binary is missing. Therefore model A/B/C,
text ablation and real browser/PDF verification are BLOCKED, not passed.
Deterministic tests cannot authorize adoption under this plan. Keep candidates
on an isolated branch and prepare replay assets; do not install or merge them.

## Final gate and rollback

Run the exact final package through all available checks, verify symlink
installation into fresh disposable CLI roots and compare read hashes. Record
the baseline, final package manifest, probe hashes, raw results and commands.
Recheck the remote branch content after saving. Distribution into a real
runtime remains pending until the full adoption gate is met. Rollback of an
unmerged candidate is simply to keep consuming the pinned baseline/main;
do not revert unrelated user changes. If later adopted, revert only the
identified candidate commits and re-run checks and installed-path hashing.
