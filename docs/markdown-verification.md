# Markdown checker verification

## Frozen acceptance contract (2026-12-04 JST)

This contract was recorded before changing `_common/scripts/_markdown.py`.
The request delegates the choice of a difficult improvement to repository
evidence. The target is the shared Markdown masking layer used to distinguish
live skill contracts from examples, not the behavior of a general Markdown
renderer or the entire repository's execution time.

| Item | Fixed scope and decision rule |
| --- | --- |
| Baseline | `b17017cb8d32e0334c57fc540bf372989643da39`; full clone, 2,408 reachable commits; no pre-existing working-tree changes. |
| Functions | `without_inline_code`, `without_fenced_examples`, `without_html_comments`, `markdown_section`, `fenced_blocks`, and their existing checker/generator consumers. |
| Correctness goal | Literal comment delimiters in inline, indented, and fenced examples cannot suppress or manufacture live definitions. LF and CRLF blank paragraphs stop inline spans. Unicode non-newline separators cannot create fence boundaries. Preserve existing matching-fence, source-order comment, section, and position contracts. In the combined block scanner, ATX headings and fences take block precedence over a preceding unmatched inline delimiter; indentation reaching column four, including spaces followed by a tab, is literal code. |
| Performance goal | For the fixed adversarial paragraph below, both `without_inline_code` and `without_html_comments` achieve baseline time / final time >= 100, with identical output. Require both the median ratio and the conservative observed min(baseline) / max(final) ratio >= 100. |
| Fixed input | `" ".join("`" * n for n in range(1, 513))`: 512 different maximal backtick lengths, 131,839 ASCII characters, no matching delimiter and no comment. The result must equal the input. Also measure 128 and 256 lengths to expose scaling, without substituting these for the target. |
| Measurement | Same Python process/environment, one worker, no concurrent benchmark/test workload, no input mutation or cache, imports/input construction excluded, one warm-up followed by seven measured calls per function/version/size; report every sample, median, range, process CPU time and separately measured peak Python allocation. |
| Ordinary workload | The complete, sorted set of tracked `.md` blobs at the baseline revision, without following symlinks. Measure both functions over exactly these bytes decoded as UTF-8; compare outputs and investigate every difference. Ordinary workload median time must stay within 2x baseline. |
| History population | All four commits touching `_common/scripts/_markdown.py` through the baseline, including their relevant parent consumer code and regression tests. Map every independently identifiable parser defect in this population to a generated property. Do not call this every historical repository bug. |
| Detection strength | Retain original regression inputs; demonstrate failure on the relevant historical implementation, or identify a deliberately reintroduced equivalent fault explicitly as mutation evidence. Compatibility-only changes must not be counted as historical defects. |
| Invariants | Length and LF positions for position-preserving masks; source-order precedence; matching fence character/minimum length; active section boundaries; finite input termination. Search for counterexamples using independent generated expectations and bounded exhaustive inputs. |
| Preservation | No runtime dependency additions, no public function signature removal, all existing blocking checks/regression tests pass, unchanged generated catalogs, no modifications to skill definitions or user data. |
| Completion | The same final source passes properties, historical/mutation detection checks, the complete existing `make check`, corpus comparison, and both performance gates. Commands, source hashes, raw results, counterexamples, limitations, and the baseline remain reproducible. |
| Not selected | Repository-wide 50% code reduction and repository-wide conversion of all historical bugs were conditional examples in the request, not selected targets. Code size is still reported honestly. |

### Specification boundary

These helpers implement the repository's documented subset, including its
blank-paragraph rule and four-space/tab literal-code handling. They are not a
CommonMark renderer: nested list/blockquote containers, escaped delimiters,
general HTML blocks, and the complete CommonMark grammar are outside the
existing API promise. CommonMark 0.31.2 sections 2.1, 4.5, and 6.1 provide
supporting context, not a claim of full conformance:
<https://spec.commonmark.org/0.31.2/> (read 2026-12-04 JST).

`without_fenced_examples` intentionally preserves line count rather than
character offsets. The other two masks preserve character offsets and LF
positions. This distinction must remain visible in tests and documentation.

### Evidence classification

Actual failing inputs are **counterexamples**. Generated tests are **tested**;
exhaustive enumeration is **bounded checking** only over its stated alphabet
and length. Timing supports a claim only on the recorded workloads. A proof
sketch or an absence of counterexamples is not a machine-checked formal proof.
No whole-implementation formal proof is claimed without an accepting proof
checker and a proved correspondence to the Python implementation.

## Baseline observations

The initial probe reproduced these errors on the baseline, before implementation:

1. `    <!-- example\n\n## Recipes\nreal\n` returns no `Recipes` section.
2. `` `before\r\n\r\n## Recipes\r\n`after `` masks across a CRLF blank paragraph.
3. `a\u2028```\nx\n```\n` yields `x` as a fenced body even though the first
   backticks are not at a physical line start.
4. `` `\n<!--\n`\n\n~~~\n## Recipes\nfake\n~~~\n `` exposes the fenced
   `Recipes` heading because line-local inline masking misclassifies a comment.
5. `` <!-- ` -->`\n```\n## Recipes\nfake\n```\n `` leaves fenced text visible
   in the direct fence-mask API because a tick inside the comment hides its end.
6. `` `literal\n# Boundary\n<!--\n## Recipes\nfake\n-->\n`end `` lets an
   unmatched tick cross an ATX block boundary and expose a commented heading.
7. `<!--\n-->```\n## Recipes\nlive\n` loses the real section when a mask is
   parsed again. The same root cause manufactures headings, dispatch labels,
   and table headers after a comment closer.
8. `## Subcommand Dispatch\n#\n**Default dispatch:** \`phase:CLASSIFY\`\n`
   counts a declaration beyond an empty H1 as part of the preceding section.

The initial attempt to time `make check` with `/usr/bin/time` could not start
because that executable is absent. The baseline run uses Python's monotonic
clock and subprocess return code instead; this is a tooling correction, not a
different workload or a successful test result.

## Results and reproduction

The final mask source has SHA-256
`389e38093552c2724c6d41581fe475100b46d04c93f3b050a4e40b33116ba569`.
Hashes of all seven production/test/verification Python files are in
[`source-hashes.json`](evidence/markdown/source-hashes.json).
The machine-readable outputs bind their conclusions to those sources.

### Performance

The frozen performance gates both passed. Times below are medians of seven
measured calls, following one warm-up; every sample and process CPU time is in
[`benchmark.json`](evidence/markdown/benchmark.json). Calls alternate baseline
and final order in one process, with no concurrent test or benchmark workload.
Input construction/imports are excluded equally; no result cache is used.

| Fixed workload | Baseline median | Final median | Median speedup | min(baseline) / max(final) |
| --- | ---: | ---: | ---: | ---: |
| 131,839-character unmatched tick paragraph: inline mask | 1,292.183 ms | 0.402549 ms | 3,210.00x | 3,036.43x |
| Same paragraph: comment mask | 2,562.980 ms | 0.070026 ms | 36,600.41x | 35,936.68x |
| Supplementary: same paragraph plus an actual comment (131,873 characters) | 2,550.564 ms | 0.619867 ms | 4,114.70x | 3,806.01x |
| All 1,555 baseline Markdown blobs: inline mask | 483.603 ms | 426.710 ms | 1.133x | 1.084x |
| Same complete corpus: comment mask | 1,045.419 ms | 118.496 ms | 8.822x | 7.931x |

The large comment-mask speedup includes a justified fast path: a string without
`<!--` contains no comment to mask. The supplementary actual-comment case
exercises the scanner and confirms that the result is not explained only by
that fast path. It is additional evidence, not a replacement for the fixed
workload. The ordinary corpus passes the <=2x slowdown guard and makes clear
that this is **not a claim of 100x for ordinary documents or `make check`**.

Separate allocation runs recorded peak Python-traced allocation, excluding
already-built input/module storage; this is not total RSS:

| Workload / function | Baseline bytes | Final bytes |
| --- | ---: | ---: |
| 512 distinct tick lengths / inline | 10,334,094 | 111,287 |
| 512 distinct tick lengths / comment | 11,389,307 | 108 |
| Actual-comment supplementary path | 11,786,013 | 264,241 |
| Ordinary corpus / inline | 1,368,089 | 770,305 |
| Ordinary corpus / comment | 1,369,106 | 213,894 |

The corpus is fixed by Git blobs, including tracked Markdown outside skills,
without following symlinks: 1,555 files, 14,599,573 characters, manifest SHA-256
`57617d1ec9db88b5e4f98491ca6de8b6cb13c9451659506200c53926a165e05c`.
Both position-preserving masks have zero output differences. The supplementary
comparison also has zero differences for `without_fenced_examples`, all
`fenced_blocks` bodies, and `markdown_section` for the `Recipes` and
`Subcommand Dispatch` titles across the same corpus. It does not claim to have
exercised every possible section-title argument.

### Correctness and detection

| Gate | Baseline / historical observation | Final-source observation |
| --- | --- | --- |
| New generated regression suite | Same 27 tests fail with 740 failing subcases on isolated baseline code; no import/runtime errors are counted as defect detection. | 27 tests pass; the independent inline oracle completes all 37,449 token sequences. |
| Additional CR-position domain | The baseline passes 552 generated cases plus the two original examples. An intermediate candidate introduced a regression. | Correct behavior restored; this is not counted as a baseline improvement. |
| Historical properties | 485 semantic failures in actual historical parents, across 11 defect families. | All 517 generated inputs pass on their repaired revisions and current sources; 1,551 executions over the three versions. |
| CRLF heading compatibility | All 12 cases pass in the parent; this was not a separate historical defect. | All 12 continue to pass. |
| Existing repository integration | Isolated baseline: all 515 tests pass. | `make check` passes all 542 tests, including the 27 new methods. Source hashes are unchanged during the run; see [integration.json](evidence/markdown/integration.json) and [integration.log](evidence/markdown/integration.log). |
| Formal proof | None claimed. | None claimed. The generated-domain check is bounded; actual counterexamples are reproduced and repaired. |

See [`markdown-history.md`](markdown-history.md) for the complete defect-to-
property correspondence, and [`history.json`](evidence/markdown/history.json)
for every historical input, expectation, result, revision, and loaded source
hash. The 740 baseline failures are retained in
[`properties-baseline.log.gz`](evidence/markdown/properties-baseline.log.gz),
with log hash and baseline identity in
[`baseline.json`](evidence/markdown/baseline.json). Existing regressions are
retained unchanged.

[`counterexamples.json`](evidence/markdown/counterexamples.json) records the
exact inputs and outputs for the eight new baseline defect families, together
with the intermediate CR regression. The intermediate source is preserved in
[`intermediate-markdown.py.txt`](evidence/markdown/intermediate-markdown.py.txt);
its reconstructed bytes match the SHA-256 recorded before the independent
review (`3c819f35...`). The baseline passes the CR cases, the intermediate source
fails, and the final source passes. This distinguishes an introduced regression
from a pre-existing defect rather than reporting both as baseline fixes.

The recorded counterexamples can also be checked directly on the final module:

```bash
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, '_common/scripts')
import _markdown
record = json.loads(Path('docs/evidence/markdown/counterexamples.json').read_text())
for case in record['cases']:
    result = getattr(_markdown, case['function'])(*case['arguments'])
    if case['function'] == 'fenced_blocks':
        result = list(result)
    assert result == case['expected'], case['id']
print('All recorded counterexamples pass')
PY
```

### Re-run

Use Python 3.12, Git with the full baseline history, the existing pinned
`requirements-checks.txt`, and Node.js for the repository integration suite.
The recorded host used Python 3.12.16, PyYAML 6.0.3, Node.js 24.22.3, and Linux;
CI separately configures Python 3.12 and Node.js 22. No macOS execution is
claimed by these local results.

```bash
python3 -m pip install -r requirements-checks.txt
make check
python3 -m unittest discover -s _common/scripts -p 'test_markdown_properties.py'
python3 _common/scripts/check_markdown_history.py --output /tmp/markdown-history.json
# Run alone after tests have stopped; this takes longer than the property suite.
python3 _common/scripts/benchmark_markdown.py --output /tmp/markdown-benchmark.json
```

To watch the new regression suite fail against the actual baseline, create a
separate checkout and add only the current test file:

```bash
git worktree add --detach ../markdown-before b17017cb8d32e0334c57fc540bf372989643da39
cp _common/scripts/test_markdown_properties.py ../markdown-before/_common/scripts/
cd ../markdown-before
python3 -m unittest discover -s _common/scripts -p 'test_markdown_properties.py'
# Expected: 27 tests, FAILED (failures=740), exit 1.
```

Keep all baseline consumers and their helpers together. Replacing only the
old `_markdown` underneath new consumers would test an invalid combination.

Code reduction was not selected. To recount the net changes without excluding
new tests or verification tools, use:

```bash
git diff --stat b17017cb8d32e0334c57fc540bf372989643da39 HEAD
git diff --numstat b17017cb8d32e0334c57fc540bf372989643da39 HEAD
```

The implementation grows to share state and retain original block provenance;
the new test and history/benchmark code is an explicit maintenance cost. This
change does not claim a smaller codebase.

### Maintained contracts and review

| Area | Result |
| --- | --- |
| Callers | Recipe generation, required/decorated headings, default dispatch, contract references, lesson extraction, and routing regressions pass. Callers that require original block starts now keep them. |
| Public contracts | Existing function signatures and return types remain; the inline/comment masks retain length and LF positions, the fence mask retains lines, and fenced bodies retain CRLF-to-LF normalization. |
| Dependencies/configuration | No dependency, Makefile target, CI workflow, or generated catalog changed. The new unittest file is discovered by the existing test target. Historical replay and benchmarks remain explicit commands. |
| Resources | One worker and the same input data. CPU samples and separately traced peak allocation are recorded; no external service, additional connection, or result cache is introduced. |
| Independent review | The review found the intermediate CR regression and the baseline empty-heading defect. Both were reproduced, fixed, and checked with neighboring valid inputs. No remaining blocking finding was reported. |
| Evidence limitations | Finite generated tests, one local Linux/Python environment, repository Markdown subset, and the stated timing workloads. No full CommonMark conformance or unbounded formal proof is claimed. |

`CODE_QUALITY_GATE`: SLD pass (shared parsing state), SEC pass (literal examples
do not supply the tested live declarations), RDB pass (explicit scans), MNT pass
(one shared classifier, no new dependency), TST pass (542 tests plus historical
replay), PRF pass (both fixed gates and ordinary guard), SCL pass within the
scanner scope (linear traversal/space argument; no formal proof). The live
skill catalog, public command tokens, and original regression suites remain.

The change affects neither a UI nor persistent application data, so UI operation,
database recovery tests, and migration artifacts are not applicable. The Git
branch, source manifests, raw measurements, and replay scripts preserve the
implementation and its evidence for review.

## Experiments and design decisions

| Experiment | Observation / falsifier | Decision |
| --- | --- | --- |
| Initial counterexample probes | The unmodified five-API layer disagreed about whether the same comment delimiter was literal. The Recipe generator actually published a fenced decoy; contract and lesson consumers counted fenced examples. | Fix shared lexical state rather than add one consumer-specific exception. |
| Initial performance probe | The fixed 131,839-character unmatched-delimiter input took 1.3590 s for the inline mask and 2.7294 s for the comment mask; both returned the complete unchanged input. These were exploratory single samples, not the final benchmark. | Remove repeated suffix matching; do not cache or truncate the input. |
| Indexed scanner | Enumerate maximal tick runs, index the next equal-length run inside a paragraph, and process comments/fences in source order. Existing consumer regressions and the first generated domain passed. | Keep a small shared scanner with existing signatures and no new dependency. |
| Full baseline Markdown comparison | Both position-preserving masks produced identical output for all 1,555 tracked baseline Markdown blobs (14,599,573 characters). | Preserve the current corpus contract while addressing generated counterexamples. Re-run on the final source. |
| Source-provenance attack | Replacing a comment closer with three spaces manufactured a fence, heading, dispatch declaration, or table header during a second parse. | Classify fences/comments together from original offsets; require the original line to supply block/declaration prefixes. Read sections before applying display masks in consumers. |
| Independent CR review | `line.strip(" \\t\\r")` introduced a regression: a CR followed by spaces, or two CRs, became a false blank line. The old implementation and independent oracle disagreed with the first scanner. | Remove only one terminal CR for CRLF handling. Add a separate generated domain for CR position/count without changing the frozen 37,449-sequence domain. |
| Empty-heading attack | Bare `#` / `##` did not end a section, so a dispatch beyond an empty H1 was attributed to the preceding section. This also failed on the baseline. | Recognize empty ATX headings as block boundaries; keep H3–H6 and seven-hash ordinary text as positive neighbors. |

The ordinary Markdown comparison is not proof that arbitrary inputs retain
behavior. Historical bugs, newly found baseline defects, and a regression in an
intermediate candidate are recorded separately. The intermediate CR regression
is not counted as a historical defect or as a baseline improvement.

### Implementation correspondence and invariants

| Property | Implementation correspondence | Evidence and limit |
| --- | --- | --- |
| Position-preserving masks keep length and LF indices | `_mask_ranges(..., columns=True)` replaces only ordered, disjoint intervals with equal-width spaces and original LF characters. | Generated raw-string tests plus exact full-corpus comparison; not a formal proof of Python execution. |
| Delimiters pair only with the next same-length maximal run in the allowed paragraph | `_inline_ends` indexes runs in reverse; the forward consumer skips a selected span. A standalone inline mask uses blank paragraphs; combined block parsing also respects ATX/fence/indented-code boundaries. | An independent, deliberately slow oracle checks all 37,449 token sequences and fixed-seed inputs; extra CR-boundary cases are a separate domain. |
| A literal delimiter does not change the surrounding comment/fence state | `_regions` consumes active comments, inline spans, and fences in source order. | Tagged-fragment generation and real generator/contract/lesson consumer tests, including baseline failures. |
| Rendering a mask cannot supply original block provenance | `active_text` uses original classified ranges; section/dispatch/table consumers also check original line starts. | Generated closer-followed-by-syntax attacks and valid new-line-separated counterparts. |
| Only a matching fence character and sufficient length close a block | `_regions` records the opening character and width, and requires a whitespace-only closing suffix. | Backtick/tilde, indentation, short/different/annotated closer combinations, CRLF, and eight non-LF separators. |
| Active H1/H2 boundaries terminate sections | `markdown_section` checks original ATX starts, including empty headings, and returns original body lines. | Generated section/decoy cases, empty-heading levels 1–7, and default-dispatch integration cases. |
| Scanning terminates for finite input | Run and line lists are finite; forward positions increase; reverse run/boundary indexes decrease; consumed mask intervals are disjoint. | Code argument and finite generated execution. No unbounded machine-checked termination proof is claimed. |

The tick index, source-order scanner, and interval replacement do linear work
in input size under the usual constant-time integer-dictionary assumption and
use O(n) additional space. This is an implementation argument, not a proof
accepted by a formal checker. It does not assert that every consumer's regular
expression, including section-title matching, has a linear worst-case bound.

### Changes to the working method

1. When a shared parser defect is found, inspect every consumer that reparses
   its output. Applying this rule exposed the manufactured dispatch/table
   cases after the first helper repair, and the consumer properties now catch
   them.
2. Generate representation boundaries independently of semantic content.
   Applying this rule to CR position/count exposed the intermediate scanner
   regression; the independent oracle remains unchanged.
3. Keep the baseline in an immutable worktree and snapshot historical helper
   imports by revision. The initial concurrent-worktree integration run was
   interrupted and excluded from evidence; the isolated baseline completed
   all 515 existing tests successfully.
4. Freeze the generator, input catalog, and comparison scope before final
   measurements. Extra counterexamples extend verification; they do not
   replace a failing original gate with an easier one.
