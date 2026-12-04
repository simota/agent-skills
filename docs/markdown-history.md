# Markdown parser history and generated regressions

This record accompanies [`markdown-verification.md`](markdown-verification.md).
The historical population is the complete set of commits touching
`_common/scripts/_markdown.py` through baseline
`b17017cb8d32e0334c57fc540bf372989643da39`, together with the directly affected
consumer implementations and regression tests in those commits. It is **not a
claim about every historical bug in this repository**.

The four changes contain eleven identifiable Markdown defect families. A family
can have several consumer symptoms; the generators retain those symptoms instead
of counting each spelling or boundary variant as another historical bug. CRLF
heading compatibility is a separate twelfth family and is not a historical
defect count.

## Reproduce the evidence

Use a full clone containing the baseline and its ancestors. Install the existing
checker dependency if necessary; no additional package is introduced:

```bash
python3 -m pip install -r requirements-checks.txt
python3 _common/scripts/check_markdown_history.py --output /tmp/markdown-history.json
```

The command executes the same generated cases against the repair's actual
parent, the repair itself, and a snapshot of the current working-tree sources.
It neither switches branches nor rewrites repository files. Temporary skill and
reference fixtures exercise the complete consumer functions, including
`lint_skill`; they do not contact a live service or read user data.

For each historical defect family, acceptance requires at least one semantic
failure in its actual parent and no failures in either its repaired version or
the current version. Compatibility cases must pass in all three versions.
Neighboring valid inputs are deliberately included: not every generated input
is expected to fail in the parent.

Exit status 0 means all these conditions hold. A missing history object, a
different historical population, an execution error, a changed source during
the run, or a failed property cannot count as success. An output file starts
with `accepted: false` and `status: incomplete`, so an interrupted run cannot
leave an older successful result presented as its own output.

The JSON includes:

- Exact parent and repaired commit IDs, current HEAD, Python/Git/PyYAML versions.
- Every generated input, independent expected value, and original-case marker.
- Every observed result and every failing input; no best-case selection.
- Source SHA-256 hashes for each imported consumer and local helper.
- A generator hash and a hash of each family's complete case catalog.
- Per-version counts, the historical-detection decision, and the final verdict.

Generation is deterministic Cartesian enumeration, so there is no random seed
to recover. Re-running the recorded generator reproduces the same input catalog.
Duplicate operation/input/expectation combinations are removed before counting;
an original regression retains its original-case marker when it coincides with
a generated boundary. The existing regression files remain intact.

## Population and source isolation

The enumeration is based on the path's complete history, not a commit-message
keyword search:

```bash
git rev-parse --is-shallow-repository
git log --format='%H %s' b17017cb8d32e0334c57fc540bf372989643da39 -- _common/scripts/_markdown.py
git diff <repair>^ <repair> -- _common/scripts/_markdown.py
```

The inspected clone contained 2,408 baseline-reachable commits and was not
shallow. The verification command compares the enumerated historical commit set
with the four explicit repairs below and refuses to silently reduce it.

| Repair | Parent actually executed | Change |
| --- | --- | --- |
| [`b94bc5f5`](https://github.com/simota/agent-skills/commit/b94bc5f5b02cd30d693ba48bbd50cd4adf4c8b9c) | `63cc659eabd4841c0137f4ec40e641cd9bada97c` | Introduce shared inline/fence masks and use them in structural and lesson checks. |
| [`bd5d9cd6`](https://github.com/simota/agent-skills/commit/bd5d9cd61c0718c3c093e9cfcce2bd20e9cb4104) | `b94bc5f5b02cd30d693ba48bbd50cd4adf4c8b9c` | Add comment masking, active section selection, and fenced-body extraction; adopt them in routing consumers. |
| [`1e213830`](https://github.com/simota/agent-skills/commit/1e2138308d4398e861a0873835142b288ce36e9f) | `b9c0da070d33aa347592bfb2aeda726947104297` | Stop inline masking at blank paragraphs in the remaining structural-check path. |
| [`350ad2b1`](https://github.com/simota/agent-skills/commit/350ad2b18cb8092a3c8c0ccc15e97622a78f2634) | `c4441dac4c718d3eddfbd39be1aeaa188924d11a` | Align physical-line splitting and comment offsets; retain CRLF section recognition. |

`Sources` obtains historical bytes with `git show <sha>:<path>`.
`RevisionImports` temporarily isolates `_corpus`, `_markdown`, and `_recipes`
and loads each from that same revision. A missing historical helper raises an
error; it cannot fall back to the working tree. Consumer source is compiled and
executed without AST slicing, source replacement, or synthetic bug injection.

Before `_markdown.py` existed, the adapters call the real
`lint-contracts.named_refs`, `lint-lessons.parse_rows`, and
`lint-frontmatter.lint_skill`. This is actual historical execution, not a mutant
claimed to reproduce history. The only installed non-stdlib package used is
the repository's existing PyYAML dependency, recorded in the evidence.

The mutable fixture globals (`REPO_ROOT`, file paths, and the battery item list)
select a controlled document. They do not change the parser or its verdict
logic. The current source files are snapshotted before the run and checked for
changes afterward.

## Defects, properties, and observed detection

The counts below were obtained by executing the script during this change.
There are 517 unique cases, each run on three versions: 1,551 executions.
The 11 defect families account for 505 cases; C01 contributes 12 compatibility
cases. There were 485 semantic failures in historical parents, zero after the
corresponding repair, and zero in the tested current source snapshot. The final
integration run must reproduce these results and supplies the final source
hashes; the counts alone do not identify a code state.

| ID | Property and generated domain | Repair | Cases | Parent failures | Repaired/current failures |
| --- | --- | --- | ---: | ---: | ---: |
| M01 | A backtick-containing info string is not a fence opener. Vary 0/1/3 spaces, delimiter lengths 3/4/5/8, and three live reference paths. | `b94bc5f5` | 37 | 37 | 0 / 0 |
| M02 | Four-column indentation or a tab makes fence-shaped text literal code; a later live reference remains visible. Vary five indentations, both fence characters, four lengths, and three reference paths. | `b94bc5f5` | 120 | 120 | 0 / 0 |
| M03 | Fence-shaped lines inside a closed comment cannot change the surrounding fence state. Vary comment contents, indentation, fence character/length, and following references. | `b94bc5f5` | 72 | 72 | 0 / 0 |
| M04 | Fenced examples cannot supply required headings, capability declarations, or lesson rows. Include commented headings and a positive case with real headings after a nested fence example. | `b94bc5f5` | 38 | 37 | 0 / 0 |
| M05 | Inert routing content cannot select a Recipe, duplicate its row, supply a default/dispatch heading, satisfy a bare-command exception, supply battery evidence/coverage, or repair a broken active template. Vary comment/backtick/tilde wrappers and three command names. | `bd5d9cd6` | 61 | 61 | 0 / 0 |
| M06 | A preceding paragraph's unmatched backtick cannot hide a later section. Vary four delimiter lengths, three blank-paragraph forms, and three section titles. | `bd5d9cd6` | 36 | 36 | 0 / 0 |
| M07 | A tick inside a comment cannot consume the comment's end and a later live section. Vary delimiter length, title, and comment payload. | `bd5d9cd6` | 16 | 16 | 0 / 0 |
| M08 | Template extraction obeys fence character and minimum closing length. Generate tilde/backtick fences, indentation, and shorter same-character markers inside longer blocks. | `bd5d9cd6` | 25 | 21 | 0 / 0 |
| M09 | An inline code span of any tested delimiter length hides a quoted intention while retaining surrounding prose. Vary lengths 1/2/3/4/7, three phrases, and inner shorter ticks. | `bd5d9cd6` | 28 | 13 | 0 / 0 |
| M10 | Inline masks cannot cross a blank paragraph to match a later span. Vary four delimiter lengths, three blank-paragraph forms, and literal/comment-shaped payloads. | `1e213830` | 24 | 24 | 0 / 0 |
| M11 | Non-LF separators in prose cannot shift a later comment's mask or erase following text. Vary eight Unicode/control separators, three repetition counts, and one-/two-line comments; compare the complete expected string. | `350ad2b1` | 48 | 48 | 0 / 0 |
| C01 | LF/CRLF headings with 0/1/3 spaces and optional closing hashes remain readable. This is compatibility, not a parent bug. | `350ad2b1` | 12 | 0 | 0 / 0 |

Expectations come from the constructed document: known live command names,
known wrapper boundaries, known required markers, and preserved surrounding
text. They are not obtained by calling another parser or copying the target's
recognition logic. For reference locations, the expected physical line is the
number of explicit LF characters in the generated prefix plus one.

M06 and M10 intentionally remain separate. The section reader stopped letting a
stray tick hide its headings in September, but the shared inline mask still
crossed paragraphs in the structural linter until October. Treating the first
repair as complete would conceal the second affected call path.

M08 includes the original long-backtick template that already worked in the
parent. Tilde templates and longer fences containing a shorter internal marker
provide its historical failures. M09 likewise retains valid one-tick neighbors.

## Original regression provenance

The original regression suites continue to protect complete surrounding flows.
The generated script retains their reproduction shapes as named cases and
expands their independent dimensions:

| Families | Existing regression source |
| --- | --- |
| M01–M04 | [`test_audit_checker_regressions.py`](../_common/scripts/test_audit_checker_regressions.py): `non_fence_prefixes`, `test_example_headings_do_not_satisfy_required_sections`, `test_capabilities_example_is_not_the_skill_declaration`, `test_a_lesson_example_is_not_a_registered_lesson`, `test_real_headings_following_fenced_example_are_checked`. |
| M05–M08 | [`test_full_routing_regressions.py`](../_common/scripts/test_full_routing_regressions.py): `RecipeSourceTests`, `RoutingEvidenceTests`, and `BatteryEvidenceTests`; [`test_audit_routing_regressions.py`](../_common/scripts/test_audit_routing_regressions.py): template section and fence cases. |
| M09 | [`test_full_checker_regressions.py`](../_common/scripts/test_full_checker_regressions.py): `test_lesson_code_spans_can_quote_the_intention_the_checker_rejects`. |
| M10 | [`test_checker_gap_regressions.py`](../_common/scripts/test_checker_gap_regressions.py): `TestInlineCodeParagraphBoundary`. |
| M11 / C01 | [`test_audit_checker_regressions.py`](../_common/scripts/test_audit_checker_regressions.py): `MarkdownMaskTests`. |

The lesson fixture's date is frozen because row extraction, not lesson aging,
is the property. `section` observations remove only trailing CR/LF characters
to compare section selection across APIs whose historical trailing-newline
representation differs. No characters inside the selected body are normalized.
`stripped_words` compares surrounding words because the historical lesson
consumer replaced code with fewer spaces; offset preservation is separately
tested on the mask API itself.

## Compatibility, new counterexamples, and limits

C01 must not be reported as a separately reproduced historical defect. The
parent of `350ad2b1` already recognized CRLF headings through `splitlines()`.
The repair's explicit CR removal maintained that behavior after switching to
`split("\n")`.

Newly found baseline counterexamples are tracked in
[`markdown-verification.md`](markdown-verification.md), not relabeled as fixes
from these four commits. They include an indented literal `<!--` suppressing a
live section, a CRLF blank paragraph crossed by inline masking, and Unicode
separators creating false fence starts in `fenced_blocks`. Their fixes and
additional properties belong to the current change's regression suite.

The commits also contain unrelated work: YAML/schema validation, escaped table
pipes and registry accounting, changed-file selection, filesystem containment,
catalog/runtime changes, and prose corrections. Those are outside the frozen
Markdown-helper history population; this table does not claim they have all
been converted to properties. Adjacent frontmatter rules about an unclosed
capability comment or marker placement after its closing delimiter remain
covered by their existing consumer regressions.

These results are **tests over an explicitly finite generated domain**, with
actual historical failure evidence. They are neither a formal proof nor a
claim of complete Markdown/CommonMark conformance. They do not establish a
speedup or a repository-wide absence of defects. The performance workload and
all-repository integration checks are separate gates, run against the same
final sources as required by the frozen acceptance contract.
