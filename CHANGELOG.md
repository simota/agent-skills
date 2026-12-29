# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

### Changed — evidence rules for evals, reviews, impact analysis and delegation (2026-12-30)

Adapted from `cursor/plugins` pstack 0.15.51 (MIT).

- `oracle` has a procedure for comparing two prompt or skill variants: register first, pilot for floor and ceiling, negative control, isolation from an installed copy, adherence read from the transcript, stop reasons beside each rate. A pair verdict that flips with the order is a tie.
- **Behaviour change (`ripple`): the report names the one fact the change is safe because of, proven by a run or labelled `unproven`.** An unproven fact rules out an unconditional Go. A scratch proof script in a temporary directory is the one exception to "no code".
- **Behaviour change (`judge`): a correctness finding is reproduced by a run where the code can run.** A finding that cannot be run ships as `evidence: read-only` with the reason; lean, style and design findings are exempt.
- `_common/SUBAGENT.md`: the brief's acceptance bar is complete, so a subagent adds no gate or review round above it. Safety and permission boundaries still bind.
- `radar` judges each test against two imagined edits: broken behavior must fail it, changed internals must not.
- `radar` and `ripple` bodies are about 34% and 43% shorter. Every recipe, its dispatch notes and its reference file stay. General testing advice, industry statistics and tables the references already hold are gone; the agent-readable output rules moved to `radar/reference/test-selection-strategy.md`, and the risk adjustments and agentic rules to `ripple/reference/analysis-techniques.md`.
- The trim was compared with the untrimmed bodies on five scripted tasks. The first comparison failed its margin with a harness that blocked test runs (Haiku 5.5 mean 85.9 before, 80.5 after). With that repaired and the text unchanged it passed: 88.7 before, 91.2 after on Haiku 5.5 (8 runs per task), 99.1 on both on Sonnet 5.6 (2 runs). Only the default recipes and `flaky` were measured.

### Fixed — contradictions between instruction pages (2026-12-22)

- **Behaviour change (`scribe`): the templates emit `REQ-`/`CFR-` IDs instead of the legacy `FR-`/`NFR-`.** PRD requirements use `001-099` and SRS requirements start at `101`, so the two stay distinct. Legacy IDs are still accepted on read.
- `cue` demo pages point at existing files and sections instead of the removed `personaFill()`, `personaWait()` and cursor helpers.
- `tome` asks for the audience level when detection confidence is `LOW`, the scale the detection reports, instead of below 0.6.

### Fixed — checkers read past a file they may not open (2026-12-22)

- `routing-oracle.py` RO-9 to RO-11 and `lint-credentials.py` no longer stop at the first file or directory the operating system refuses to read, such as a `*secrets*` name in a sandboxed shell. Every other file is checked, and each unread path is its own blocking finding (`unreadable-file`, CR-3).

### Changed — model-known and outdated reference content removed (2026-12-22)

- 659 candidate references were reviewed. Tutorials, definitions and standard code samples were cut; thresholds, routing, handoffs, output templates, safety rules and version traps stay. Seven files are gone: six merged into a sibling or dropped, and `tuner/reference/postgresql-19-preview.md` replaced by `postgresql-19-performance.md`.
- Versions, deadlines and product status were checked and updated, among them PostgreSQL 19, OWASP LLM Top 10 2026 (IDs renumbered), the Google Play 16KB deadline, Opsgenie's retirement and Swift 6.4.
- **Behaviour change (`nexus` apex, `echo`): the "WCAG 3.0 Bronze ≥ 3.5" gate is now "WCAG 2.2 AA failures = 0".** The WCAG 3.0 draft defines no 0-4 score.
- **`hone` hook references follow the current hooks specification.** Guard scripts return decisions inside `hookSpecificOutput` and stay silent when nothing matches, so they no longer auto-approve commands; `timeout` values are seconds, a deny wins over an earlier ask, PEM keys are detected, and the MCP pin check detects changes.

### Changed — repository conventions enforced by checks (2026-12-22)

- **Removed: `AGENTS.md`, `CLAUDE.md` and `docs/REPOSITORY_GUIDE.md`.** The rules a check can hold moved into the checks below; the remaining sentences did not improve two benchmark tasks run three times each.
- `lint-commits.py` checks type, subject length, tool metadata and actor names in the commit-msg hook (`make hooks`) and in CI, PR title included.
- **Behaviour change (checkers): `lint-frontmatter.py` H1–H4 and ST1 and `routing-oracle.py` RO-5 now block.**
- `lint-contracts.py` CD-7 (required contract links), CD-8 (Complexity Budget of new contracts and skills) and CD-9 (roster surfaces); `lint-credentials.py`; a test that fails when a documented rule has no failing case.

### Changed — instructions refreshed for current models (2026-12-22)

- **Behaviour change (`nexus`): a chain step no longer always spawns an agent.** Nexus spawns for independent verification, parallel write ownership, or work large enough to repay a new session, and runs small steps inline with the specialist's SKILL.md loaded. Independent verification (Q9) is unchanged.
- **Behaviour change (`_common/OUTPUT_STYLE.md`): response tiers no longer carry line counts or "one tier below your first instinct".** The Sufficiency Floor decides length.
- A Phase 0 or Scarcity Gate confirmation that states the model, scale and cost satisfies the F8 cost gate on every hub, not only on Fable 5.
- `canvas`, `cast`, `cue`, `ink`, `lens` and `stage` ask about size only when the work would exceed what the user requested.
- Model tables, API support lists and computer-use guidance cover the 5.5 and 5.6 generations, Fable 5.2 and Haiku 5.5. Recipes name capability tiers instead of model generations.
- Pointers to `_common/OPUS_5_AUTHORING.md` P5 describe what P5 says (name the deciding evidence) instead of thinking depth.

### Fixed — Markdown source boundaries and mask cost (2026-12-04)

- Shared Markdown masks classify comments, code spans, and fences in source order. Literal comment markers in multiline or indented examples cannot hide live definitions or expose fenced examples; CRLF blank paragraphs, non-LF Unicode separators, and empty ATX section boundaries are handled consistently.
- Recipe, heading, and dispatch consumers check original line starts so masking a comment cannot manufacture a declaration. Section selection precedes example masking in the routing consumer.
- Backtick spans use an index of maximal delimiter runs instead of repeatedly matching suffixes. The fixed 131,839-character unmatched-delimiter benchmark exceeds 100x for both inline and comment masks; ordinary-corpus measurements, memory, every timing sample, and the limited claim are recorded in [the verification report](docs/markdown-verification.md).
- Add independent generated properties, historical execution of eleven parser defect families, preserved counterexamples, and reproduction commands. No runtime dependency is added; existing regression tests remain.

### Changed — fix ladder, premise and guard rules; plainer prose (2026-11-08 – 2026-11-14)

- **`_common/MECHANISM_SELECTION.md` orders fixes by enforcement strength.** A recurring failure must move up a rung instead of gaining another sentence at the same level, and a bare prohibition must state the criterion that decides it (#68, 6a5dd40).
- `_common/ADVERSARIAL_REFUTATION.md` runs mechanically decidable claims before convening a panel, so argument is spent only on the residue (#68).
- `builder` plans a new interface as caller usage plus a type skeleton and treats a cascade of `any`/casts/workarounds as a design failure (#68). It accepts a guard, retry or swallowed error only for a legitimate state, and fixes every site with the same fault (07315db).
- `scout` tests the shared premise after two failed hypotheses or fixes that rest on it; `bolt` reports a difference as inconclusive without a named limiter, tuned sides and checked errors (07315db).
- `_common/INTERACTION.md` settles an observable fork with a throwaway sketch instead of a question; `_common/SUBAGENT.md` has the parent read the diff rather than the report, and gives follow-up rounds to a fresh subagent (07315db).
- Checkers: `task-battery-check.py` and `routing-oracle.py` read one removed-skill list (`_corpus.REMOVED_SKILLS`); the battery's stale-name guard used to cover only a subset (f34f395). Eight regression tests that failed only on macOS (unresolved `/var` temp paths, GNU-only `sed -i`) now pass there (8a629af).
- READMEs, `AGENTS.md`, `CONTRIBUTING.md`, `docs/REPOSITORY_GUIDE.md`, `index.html`, shared protocols and several skill references were rewritten to drop AI-style padding without changing their facts. The repository guide no longer keeps a dated change history; this file is the record.

### Changed — checkers close bypasses; pre-commit hook covers every template (2026-10-26)

- **Behaviour change (checkers): rules that passed what they claim to catch now block.** `routing-oracle.py` RO-6 requires the Bare-subcommand exception itself (its sub-bullets included) to route to `GATE` — "enters CLASSIFY at `GATE`", "reaches GATE" — since the Default dispatch flow above it always names GATE and a bare mention passed "skipping `GATE`" (negations such as "Never enters" / "doesn't route to" do not count); RO-1's cross-skill shorthand needs its owner opening a code span (`` `rally/SKILL.md` ``) or as `<…-orbit-skill-root>/`, not as a word in prose (`chain`, `field/value`). `task-battery-check.py` keyword items require the keyword's `signal-keywords.md` row to route to the battery's Recipe, not just to exist. `lint-contracts.py` CD-6 rejects a tier other than `spine` / `domain` / `orchestration` / `authoring`, and CD-5 reads `.sh` references. `lint-lessons.py` LS-1 treats `**TBD**`, `_TBD_`, `TBD.` and `**TBD**.` as empty, and LS-2 rejects `べき` ("should") but not 〜きる verbs such as 調べきる. `lint-project-local.py` PL-3 reads directory (`_templates/learning-loop-kit/`) and `./`-prefixed references. `lint-frontmatter.py` F1 rejects `claude`/`anthropic` anywhere in a name, as the skill spec says, not only as a prefix. `_recipes.py` reads a Recipe named `-` as a row.
- `lint-instructions.py` I1 also reads noun-first counts (`スキル数は 90`, `Skill count: 90`) — a bound or range (`7 個以下`, `3〜7`, `3～7`, `7 at most`) stays a rule — and no longer reads a fenced example as a claim.
- **Behaviour change (hook): a commit touching anything under `_templates/` runs `make check`.** Only `learning-loop-kit/` was listed, so a change to `design-feedback-kit/`, which a launch test gates, ran the catalog tests alone. Rerun `make hooks` (validate reports `hook stale`).
- `launch/scripts/html-to-pdf.sh` names the cause when the browser itself reported refusing to start without its sandbox (running as root), instead of only asking for an install.

### Changed — `orbit` runner keeps checkpoints across signals; checkers close bypasses (2026-10-23)

- **Behaviour change: a signal saves an interrupted `CONTINUE` only while an iteration is in flight and unsaved.** Before the loop (the `DONE` resume gate included) it used to overwrite the loaded checkpoint, so a `DONE` loop reran its executor and, before the state was loaded, `NEXT_ITERATION` and the branch fields were reset; after an iteration was saved (during `notify.sh`) it saved that iteration again, running the executor past `MAX_ITERATIONS`.
- **Behaviour change: an auto-commit a pre-commit hook rejects stops `BLOCKED`** with the work recorded as the loop's own (`loop-dirty-paths.nul`), instead of ending the runner under `errexit` with no state or footer.
- **Behaviour change: `MAX_ITERATIONS`, `RETRY_LIMIT`, `RETRY_BACKOFF_BASE`, `CIRCUIT_THRESHOLD`, `CIRCUIT_COOLDOWN`, `TOOL_TIMEOUT` and `MAX_LOG_SIZE` must be whole numbers, and `CONVERGENCE_WINDOW` at least `2`;** anything else is `[ABORT]`. `TOOL_TIMEOUT=2m` used to skip the squash silently and still report `DONE`. A run whose origin branch would be the iteration branch is also `[ABORT]`.
- Also fixed in the runner: the placeholder gate no longer scans the dirty baseline (pre-existing user work it never commits), so a `TODO` there cannot hold `DONE` back.
- **Behaviour change (checkers): `validate-recipes.py` R-REC-05 blocks a missing or suffixed `## Recipes` heading** (lint-frontmatter ST1 is advisory, and a suffixed heading skipped every Recipe rule), and an externalized registry's `Default Recipe:` declaration is required and compared in bold form too. `lint-contracts.py` CD-6 (missing `Tier:` line) blocks.
- Checkers also fixed: `lint-instructions.py` I1 reads AGENTS.md's "N repository-local operating extensions" as the project-local count; `lint-lessons.py` rejects "be more careful", Japanese intentions (`忘れずに` …) and placeholder mechanisms, checks a row without its leading pipe, and resolves a `` `path` § Section `` Where; `lint-project-local.py` PL-3 reads `.sh` references; `routing-oracle.py` RO-1 accepts a bare `reference/X.md` shorthand only when the citing line names its owning skill; `generate-index-subcommands.py` fails on a Recipe row with no description cell instead of dropping it.

### Changed — `orbit` runner closes executor bypasses of its pins and caps (2026-10-23)

- **Behaviour change: a pin or `goal.md` violation now outlives the run that found it.** The runner records it in `.pin-violation` after the executor has exited and refuses to start while it exists, because pins are re-taken whenever their files are missing: an executor that weakened `verify.sh` and `goal.md`, deleted both pin files and exited non-zero used to be re-pinned on the next start and finish `DONE verify=PASS`. Pins are now also checked on the `TOOL_FAILURE`, timeout and circuit exits and on every catchable signal whose default action ends the runner, all of which are now trapped (a terminal hangup, `SIGXCPU` or `SIGPIPE` used to end the runner without saving state). A runner killed with `SIGKILL`, or a process that escaped the executor's process group, records nothing, so isolating the executor stays operator hardening. Clear it with `recover.sh --repin-goal` once the files are the intended baseline.
- **Behaviour change: a `PIN_PATHS` directory pins the ignore rules that decide its listing** (`info/exclude`, `core.excludesFile`, each `.gitignore` above and below it). Adding an ignore rule mid-run used to hide the file added next; it is now a pin violation, editing the root `.gitignore` included. A `.gitignore` a tool writes inside an already-ignored cache directory (`.pytest_cache/`) is not pinned; list such caches in the root `.gitignore` before the run.
- **Behaviour change: an iteration whose executor left `HEAD` off the iteration branch stops `BLOCKED` before committing.** Its edits used to be auto-committed to whatever branch it checked out, `main` included; a rerun returns to the iteration branch.
- Also fixed in the runner: the USD caps are checked before each retry (a failed attempt that spent past `USD_PER_RUN_CAP` used to buy every remaining retry), `ADAPTIVE_TIMEOUT` reads only integers from the executor-writable `.iter-timings.log` (an expression there ran in the runner through bash arithmetic, and a non-numeric line killed it at start), and a signal during the post-`DONE` squash keeps the `DONE` checkpoint and marks the squash pending instead of rewriting it as `CONTINUE` and rerunning the executor.
- Checkers: `validate-recipes.py` counts a list-item `Default dispatch` toward R-REC-01, `routing-oracle.py` RO-6 reads the exempt list to the end of its sentence (past an abbreviation, and not into the text after it), and RO-3 checks the Primary Chain column it documents as well as Recipe Hints.

### Changed — `orbit` runner refuses unbounded runs and pins artifacts (2026-10-19)

- **Behaviour change: the generated `run-loop.sh` refuses to start when `LOOP_TIMEOUT`, `USD_PER_RUN_CAP` and `USD_PER_ITER_CAP` are all 0.** Set one of them, or `ALLOW_UNBOUNDED_RUN=true` for an attended run.
- **Behaviour change: `verify.sh`, `PROMPT.md` and `.claude/settings*.json` are now sha256-pinned at first start (`ARTIFACT_PINS=true` by default; `PIN_PATHS` adds trees such as `tests`).** A change mid-run stops the loop BLOCKED, as does deleting or rewriting `.pins.sha256` itself (its digest is held by the runner from start, and likewise `.goal.sha256`'s value; a symlink in or named by `PIN_PATHS` is pinned by its target); pins are checked before `verify.sh` runs and it runs as a pin-matched copy, so a replacement that restores the original before exiting cannot pass; `recover.sh --repin-goal` re-takes the pins after an intended edit.
- **Behaviour change: `LOOP_TIMEOUT`, `EXEC_TIMEOUT` and `KILL_GRACE` must be whole seconds and the USD caps plain amounts.** A value such as `1m` or `2.5` used to pass the refusal yet disable the deadline; it is now `[ABORT]`. The bootstrap's next-step hint includes `LOOP_TIMEOUT=<seconds>`.
- **Behaviour change: `recover.sh` keeps a `DONE` iteration as `DONE`.** The runner re-runs the DONE gate on every `DONE` resume. A rejected checkpoint is rewritten as `CONTINUE`, or as `BLOCKED` when no iteration is left under `MAX_ITERATIONS`. No iteration branch is created when no iteration can run.
- Also fixed in the runner: a recovered `DONE` checkpoint now re-runs the DONE gate, symlinked paths no longer leak runtime files into commits, a resumed loop keeps its own uncommitted work while paths a human dirtied during the pause join the dirty baseline, squash failures print the footer and a rerun after any failed squash (conflict, rejected summary commit, stash restore) reports the pending summary branch (`.squash-pending`) instead of opening a new `-N` one, stop signals reach the executor's whole process group promptly, grandchildren included (TERM, then KILL to the group after `KILL_GRACE`), descendants left behind when a job's top process exits are reaped within the grace and never past the hard limit (they used to outlive it), a command's own exit `124`/`137` no longer counts as `LOOP_TIMEOUT` exceeded, a `PIN_PATHS` directory ignores gitignored build output (a pinned directory that is itself ignored hashes every file instead of nothing), state files are replaced atomically, and generated squash messages drop assistant session/tool metadata for every engine (Claude, Codex and others) while keeping human co-author trailers.

### Changed — `apex` always confirms before launch (2026-10-16)

- **Behaviour change: `apex` no longer auto-proceeds after a timed objection window.** Its launch gate is the Confirm-before-launch tier in every Mode, `AUTORUN_FULL` included: it shows the selected goal and requires an explicit Y / edit / abort. With no response it persists the Phase 0 goal artifact and stops (resumable) instead of launching (#58, ba48839).

### Fixed — handoff-bundle schema and storage path (2026-10-16)

- **`_templates/handoff-bundle.template.json` is now a real JSON Schema.** It declared JSON Schema yet accepted any JSON, and later typed only some of its required fields, so a bundle with a null `intent` or `code_instructions` validated and atelier's schema-valid exit criterion could not fail. Every required field is now typed, and `bundle_id` has a fixed pattern (#58, ba48839).
- **Bundles are stored at `.agents/atelier/{bundle_id}.json`** (was `.agents/atelier/bundle-{slug}-{date}.json`), so the file name carries the same unique id as the bundle (#58, ba48839).

### Removed — magi's Blue Ocean lens claim (2026-10-19)

- **`magi`'s CAPABILITIES_SUMMARY no longer advertises a Blue Ocean lens.** Its backing reference, `magi/reference/strategy-simulation/blue-ocean-strategy.md`, was deleted on purpose in the generic-reference audit (#50, e307415), which made the 2026-08-20 entry below ("Both files are now in place") stale for that file. The claim is dropped rather than the file restored.

### Fixed — repository-wide review passes (2026-10-10 – 2026-10-16)

- **#53 (1e21383), #54 (4537a3e):** stale catalog and README claims corrected; routing hints re-pointed to subcommands that exist, enforced by new routing-oracle checks RO-9 (routing-matrix hints) and RO-10 (corpus-wide subcommand pointers); overlapping ownership claims settled; portable launch report scripts.
- **#55 (350ad2b):** silent-pass gaps in validators closed; the Compass Recipes directory generator gained `--check` and joined `make validate`; shared contracts reconciled (`AUTORUN_FULL` is the default mode everywhere).
- **#56 (86e932e):** blocking checkers made observable when stubbed; `make link` stops picking up non-skill directories; the catalog tests skip locally without Node.js.
- **#57 (41329a6):** handoff tokens aligned between senders and receivers, enforced by RO-11; protocol contradictions resolved; the pre-commit hook detects that it is stale.
- **#58 (ba48839):** recipe contracts reconciled, learning-loop kit gates made real, RO-11 retired-name gaps closed.

### Added — generated `index.html` subcommands (2026-10-12)

- **The landing page's recipe list is generated from each SKILL.md Recipes table** by `_common/scripts/generate-index-subcommands.py`, replacing a hand-kept copy that had drifted; `make validate` runs it with `--check` and fails on a stale page (4d4802b).

### Added — validation entry points and the pre-commit hook (2026-08-21 – 2026-10-15)

- **`make hooks`** installs a repository-managed pre-commit hook (4d4eeea); it checks a snapshot of exactly what will be committed (#43, bd5d9cd).
- **`make test-catalog`** runs only the fast catalog regression tests; the hook runs `validate` + `test-catalog` on every commit and the full `check` when scripts, tests, or files the tests read change (86e932e, 41329a6).
- **`make validate` reports the hook state** — `hooks on`, `hooks off`, or `hook stale` when the Makefile's hook recipe changed since installation (41329a6).
- **`_common/scripts/lint-project-local.py`** validates the project-local skills: registry/roster agreement, canonical ↔ mirror identity, and resolving shared-contract symlinks (PL-1 – PL-3), wired into `make validate` and CI (#44, 36e6030).

### Added — `make link` installer (2026-08-21 – 2026-09-17)

- **`make link` / `make unlink` / `make status`** symlink this repository into the Claude Code, Codex CLI and Antigravity CLI skill directories **per entry**, not as one whole-repo link: the CLI directory stays real, an existing skill of the same name is reported and skipped, and `unlink` removes only this installer's links (b81655c, ced3569). Per-CLI targets: `link-claude`, `link-codex`, `link-agy`.
- **agy links go to `~/.gemini/antigravity-cli/skills`** (6257e73).
- **Codex links moved from `~/.codex/skills` to `~/.agents/skills`**, the directory current Codex CLI reads (#47, 35ffd55).

### Removed — retired skill packages (2026-10-16)

- **Deleted the 31 retired packages under `.archive/` before their documented retention dates (2026-11-17 / 2026-11-18).** No checker, route or installer read them; they remain recoverable from git history at the commit before this removal.

### Added — contract-delivery checking, and every SKILL.md body under the size advisory (2026-08-20)

- **`_common/scripts/lint-contracts.py` asks whether a contract can reach a running agent.** Nothing under `_common/` loads automatically; it arrives only because a file already open names it, and a reference resolves from the skill's own directory. Neither condition was checked anywhere. CD-1 compares the spine roster in `OPERATIONAL.md` against the files declaring `Tier: spine`; CD-2 measures per-skill reachability depth; CD-3 finds contracts no skill can reach; CD-4/CD-5 catch a named path that resolves for a reader browsing the repo and to nothing for the agent; CD-6 catches a missing tier line. `--report` prints the depth table. Wired into `skill-lint.yml`, `CONTRIBUTING.md`, and the 30-day evaluation cycle.
- **Two findings it produced are fixed.** `WORK_GATE.md` declared `Tier: spine` while Contract Precedence never listed it, and `architect/` named `_templates/SKILL_TEMPLATE.md` without the symlink to reach it.
- **Every spine contract now reaches all 90 skills directly.** `OUTPUT_STYLE.md` was named by 20 skills and `WORK_GATE.md` by none; both arrived only through an intermediate document, which makes "in effect on every run" a claim the corpus did not support. Each `## Operational` section now opens with the same spine line, and the 110 pure-pointer lines it supersedes are gone. With the baseline clean, CD-2 blocks on indirect delivery.

### Changed — SKILL.md bodies moved below the 7000-token advisory (2026-08-20)

- **Corpus body total 615,994 -> 590,524 tokens, and `lint-frontmatter` reports no findings across all 90 skills.** Every reduction is a move or a verified duplicate; no section was summarised away.
- **Eighteen skills now use the Recipes escape hatch** in `_common/RECIPES.md` that only `nexus` had used: the table moves to `reference/recipes-index.md` and the SKILL.md keeps a dispatch allowlist. SKILL.md keeps what is needed to *choose*; the registry holds what is needed to *execute*.
- **Twelve Reference Maps split the way nexus splits its own** — shared-contract rows and a pointer stay, per-file read-triggers move to `reference/reference-index.md`. Rows naming a spine contract moved too, since the spine line now names those files directly.
- **Removed as duplicates:** builder's per-subcommand gate table (`recipe-verify-gates.md` carries all thirteen in fuller form), magi's per-Recipe VERIFY table (`decision-templates.md` likewise), scribe's `## Logging`, nexus's Core Rule 10 and five Reference Map rows repeating a file already named at its decision point, and the `## Git Guidelines` / `## Output Language` restatements in six skills.

### Changed — the recipe-count warning now records its review (2026-08-20)

- **`tome`'s four platform recipes folded back into `article`.** `note` / `zenn` / `qiita` / `devto` shared one reference and one activation condition, and `article` already selects the platform at FRAME — they were parameters, not recipes. All four still dispatch, as documented aliases for `article <platform>`. 16 recipes -> 12.
- **`REC04_REVIEWED` records a completed consolidation review instead of leaving a warning nobody can act on.** The 2026-08-20 review measured, per skill, how many recipes collapse onto one `Read First` set: a recipe with its own method reference is breadth, recipes sharing one reference *and* one activation condition are duplication. Only `tome` had the latter. The other nine entries carry the count reviewed and what the review found, and the exception is bounded by that count — a skill that grows past it warns again.
- **`_common/RECIPES.md` documents the exception** and the test that separates duplication from breadth, so an entry cannot be added to quiet a warning without doing the review.
- **`routing-oracle`'s two RO-3 warnings are left as warnings.** That checker's own note says a reviewed exception downgrades the message and not the severity, because RO-3 guards a correctness property — producer is not verifier — where a stale exception would hide a real defect. Both entries were re-checked against the current chains and still hold.

### Fixed — absorption residue from the 2026-08-20 consolidation (2026-08-20)

- **`magi` kept two marks of absorbing `helm`.** The Strategy Simulation row sat in the two-column Signal Keywords table instead of the five-column Recipes table, so it rendered broken and `simulate` was never registered as a Recipe. The `**vs Helm**` overlap boundary had been renamed to `**vs Magi**`, comparing Magi with Magi. `hone` carried the same defect from absorbing `anvil`.
- **One capability claim had no content behind it.** `magi` claims SWOT and Blue Ocean lenses, but `blue-ocean-strategy.md` and `strategic-calibration.md` were left behind when `helm` was absorbed — four of the six claimed lenses (PESTLE, Porter, Ansoff, BCG) had backing and those two did not. Both files are now in place.

### Removed — over-migration and a cost axis that could not work (2026-08-20)

- **Removed 34 migrated reference files that nothing referenced.** The consolidation carried 88 files into the active tree; 34 were named by no SKILL.md, no Recipe "Read First", and no other reference — a 38% orphan rate against a 7.5% corpus baseline (measured across `scout`, `judge`, `oracle`, `atlas`). The complete pre-merge sets remain in `.archive/` with restore instructions, so nothing left the repository. Two further files orphaned by the removal itself were taken in the same pass; the tree is now stable at 53 with zero dangling pointers. One file with no archive copy (`environment-autorun-schema.md`) was moved into `.archive/anvil/` rather than deleted.
- **Removed the `CST` axis from `WORK_GATE`.** It was self-assigned with no external check and no budget to measure against — `_common/TOKEN_ECONOMY.md` §5 states plainly that no per-skill cost figure is derivable here, and the axis's own definition conceded there is no "over budget" band. An axis that can only ever read ★★★★★ already meets this file's removal condition, so it was met before shipping. `WORK_GATE` is now five starred axes plus `RSK`.
- **Restored `_common/REVERSE_FEEDBACK.md` to a single tier.** Adding `rework_required` had given one file two tiers — `authoring` for most types, binding during user work for one — which the precedence model in `OPERATIONAL.md` § Contract Precedence does not support (one tier per file, stated on the line under the title). The refusal now lives entirely in `_common/HANDOFF.md` § Handoff Admission Gate, message shape included (`HANDOFF_REFUSED`, carrying the numbered condition, the receiver's `IN`, the named missing artifact, and the bounce count). `REVERSE_FEEDBACK.md` is advisory-only again and states so.

### Added — Handoff Admission Gate: quality-based send-back between agents (2026-08-20)

- `_common/HANDOFF.md` § Handoff Admission Gate lets a **receiver refuse a handoff at intake** and return it unworked. Intake is the only point where rework is cheap; once the receiver has built on a bad input, unwinding costs more than the original redo would have.
- **Five refusal conditions, all checkable against something outside the sender's account of its own work**: unresolved `RSK: risk`; a missing field or a locator that does not resolve; an `OUT` rung below the floor the change class requires (`_common/EVIDENCE_LADDER.md` `R01`–`R21`); a `Completed` item presented as `Verified`; or the receiver's own `IN` at ★★☆☆☆ or below with a named item the sender held and did not pass.
- **The sender's own stars never trigger a refusal.** `FIT`, `EVD`, `CLR`, and `CST` are self-assigned testimony with no external check, and `_common/TOKEN_ECONOMY.md` §6 forbids wiring a self-certified figure into a gate. The one star-driven condition uses the **receiver's** `IN` — an independent read of what actually arrived — and still requires naming the missing artifact.
- **One bounce per handoff edge, then escalate.** A second failure on the same condition becomes a typed residual plus a user question; there is no third attempt. When the sender cannot satisfy the refusal because the information does not exist, it converts to a `blocked-external` / `out-of-contract` residual and the receiver proceeds with the gap recorded — a chain never stalls on an unobtainable input.
- **The receiver is accountable for refusing.** A refusal answered with content already present in the original handoff is recorded as a receiver-side defect, because refusal costs the sender a full rerun. Refusal is unavailable at `Skip` tier.
- `_common/REVERSE_FEEDBACK.md` gains the `rework_required` feedback type as the message form of the gate, and its tier line now states the exception: the file is `authoring` for its advisory types, but `rework_required` binds during user work.
- `nexus/reference/output-formats.md` marks a reworked spoke `↺` in the Work Gate Matrix with the refusing skill and the missing item; Nexus arbitrates the one-bounce rule so a silently rerun step cannot report a smaller cost than it paid.
- `nexus/reference/error-handling.md` states the boundary: `L1`–`L5` owns **a step that failed**, the admission gate owns **a step that succeeded and delivered something unusable**. A refusal is not a retry — it consumes the edge's single bounce, not an attempt budget, and returns work to the sender rather than re-running it in place.

### Added — `WORK_GATE`: a per-deliverable verdict every skill emits (2026-08-20)

- `_common/WORK_GATE.md` defines six `★1–5` axes — `IN` (input quality: what the work had to go on) · `FIT` (scope match) · `EVD` (claims tied to checkable evidence) · `OUT` (output quality: the `EVIDENCE_LADDER` rung actually reached) · `CLR` (usable by the named consumer) · `CST` (effort proportional to the deliverable) — plus `RSK` (irreversible / security / privacy / unauthorized spend), which is `pass | risk` and **never starred**: a floor is not a gradient, and `★★★☆☆ safe` invites trading exposure against a well-written report. `RSK: risk` blocks completion.
- **Stars are per-axis and are never summed, averaged, or weighted.** There is no overall rating, no chain average, no gate total. A composite is what lets a bad axis be offset by good ones; `nexus/reference/quality-iteration.md` § UQS is the existing weighted composite and is explicitly not the precedent followed.
- **Bands are coarse on purpose**: assign the highest band whose *complete description* is true, the rule `nexus/reference/confidence-scoring.md` § Discrete Evidence Bands already establishes (*pseudo-precision is not evidence*). `n/a` replaces the stars and carries a reason — never rendered as ★1, never counted as ★5.
- **`IN` separates a bad brief from bad work.** ★1 `IN` with ★4 `OUT` is a good run on a poor request, and nothing in the repository could previously say so. Read as a column across a Nexus chain, a degrading `IN` is a handoff defect no single spoke's gate can show.
- **`OUT` is anchored, not self-graded**: the band is the `E0`–`E6` rung the strongest available check stands on, which a reader can inspect. It subsumes the earlier `VER` axis — `E3`+ requires an oracle independent of the producer, so "independently checked" is the ★3 boundary rather than a separate line.
- **`CST` is stated in observed counts — subagent spawns, files read/written, tool-call rounds — never in tokens.** `_common/TOKEN_ECONOMY.md` §5 is a standing limit: no per-skill token figure is derivable from this repo's data, so a token estimate would be a fabricated measurement. There is no "over budget" band because there is no budget this repository can measure.
- Wired into `_common/OPERATIONAL.md` § Completion Contract, which is `spine` tier and already reaches all 90 skills — no per-skill SKILL.md edit, and no per-skill token cost. Emission scales with the planning tier: Skip emits only `RSK` when not `pass` plus any axis at ★★ or below; Light and Full emit all seven lines.
- `nexus/reference/output-formats.md` § Work Gate Matrix renders spoke gates as skills × axes with no totals; any `RSK: risk` surfaces as a blocker at the top of the envelope.
- Closes a real gap: only 23 of 90 skills wrote code and therefore reached `CODE_QUALITY_GATE`'s `SEC` floor. The other 67 emitted no quality signal at all.
- Stated limit, in the file: stars measure process and evidence, not correctness, and four of the six (`IN`, `FIT`, `CLR`, `CST`) are self-assigned with no external check. The Complexity Budget's `removal` condition includes dropping any single axis that never leaves ★★★★★ across a `darwin` evaluation cycle.

### Changed — consolidate global roster to 90 skills (2026-08-20)

- Retired 10 low-reachability skills into broader owners, preserving their capabilities, recipes, and reference material: `trawl` → `vector`, `grok` + `anvil` (CLI/TUI) → `builder`, `anvil` (personal environment) → `hone`, `bond` → `growth`, `morph` → `scribe`, `mint` → `radar`, `relay` → `gateway`, `riff` → `flux`, `helm` → `magi`, and `tempo` → `weave`.
- Selection evidence was inbound COLLABORATION_PATTERNS partners, `nexus/reference/` routing reachability, and peer SKILL.md mentions — not description similarity. Pack membership was excluded as a retention signal after the audit found semantically broken Tier-3 assignments (`trawl` filed under `package-gen`, `mint` under `ai-eval`).
- Added 12 recipes so every absorbed capability has a reachable owner: `vector crawl`, `builder grammar`/`cli`, `growth retention`, `scribe convert`, `radar fixtures`, `gateway messaging`, `flux ideate`, `magi simulate`, `weave schedule`, `hone env`/`automate`.
- Migrated 69 reference files into namespaced subdirectories under each owner (`vector/reference/crawl/`, `magi/reference/strategy-simulation/`, …); the full pre-merge reference sets remain in `.archive/`.
- Archived the 10 source packages under `.archive/` with owner mappings, a review deadline of 2026-11-18, and explicit restoration steps.
- Updated routing, disambiguation, boundaries, project affinity, skill packs, profiles, catalogs, public documentation, and the generated Recipes directory for the 90-global + 3-project-local roster.
- Extended the task-battery stale-agent guard from 5 to 15 retired names so a reintroduced reference fails the check.

### Changed — consolidate global roster to 100 skills (2026-08-19)

- Absorbed 11 narrowly scoped skills into broader owners while preserving their recipes and reference material: `cull` → `chain`, `director` → `cue`, `harvest` → `launch`, `zine` → `tome`, `sage` + `summon` → `magi`, `sketch` → `builder`, `crest` → `compete`, `clause` → `canon`, `latch` → `hone`, and `hearth` → `anvil`.
- Archived the 11 source packages under `.archive/` with owner mappings, a retain-through date of 2026-11-17, and explicit restoration steps.
- Updated routing, skill packs, profiles, catalogs, public documentation, and the generated Recipes directory for the 100-global + 3-project-local roster.
- Clarified the active-roster counting convention and corrected stale 111/123/124-skill labels in the public catalog and contributor documentation.

### Changed — Builder reference grounding (2026-08-19)

- Replaced 15 general language, architecture, domain, frontend, implementation, and AI-coding primers with `builder/reference/implementation-policy.md`, a repository-first decision and toolchain-grounding policy.
- Rewired Builder recipes and Kotlin/Rust/Swift specialist references to preserve role-specific checklists while requiring local toolchain evidence for version-sensitive claims.
- Removed frozen chapter links and dependency defaults that could override repository conventions or drift from current primary documentation.

### Changed — skill consolidation and profile repair (2026-08-19)

- Absorbed `accord` into `scribe` as the cross-team `unified` L0-L4 recipe while preserving BDD, traceability, stakeholder, RACI, and staged-elaboration references.
- Absorbed `oath` into `canon` as regulatory compliance recipes while preserving SOC 2, PCI-DSS, HIPAA, ISO 27001, GDPR/EU AI Act, audit-readiness, vendor-risk, and Policy as Code references.
- Archived both merged-in skill packages under `.archive/` with 90-day reactivation instructions; roster 124 → 122.
- Repaired all filtered profiles after the 2026-06-06 rename set, removed the retired `mentor` entry, and added `chisel`, `loom`, and `pdm` to their declared packs.

### Added — `chisel` skill: prompt → executable specification (2026-08-18)

Closes a gap no existing skill held: taking a **supplied prompt** as the object and converting its vague wording into rules that can be executed and scored. Roster 123 → 124.

- **New skill `chisel`** (SKILL.md + 5 references): seven-class ambiguity detection (quality / quantity / explanation level / style / design / technical / judgment) plus open semantic detection for missing actors, objects, comparisons, and scope; ten dispositions (`QUANTIFY` / `BEHAVIORALIZE` / `CRITERIA` / `DECOMPOSE` / `AUDIENCE` / `CONDITION` / `DATE` / `PARAMETERIZE` / `KEEP` / `DELETE`); the Numeric Licensing Cascade against fabricated precision; role decomposition into six slots so no bare title or credential claim survives; an **ambiguity budget** so terms left open are deliberate and recorded; and an eight-item Exit Checklist that blocks delivery. Recipes: `spec` (default) / `scan` / `role` / `audit`.
- **Boundary vs `oracle`**: Oracle owns the prompt *system* — few-shot policy, structured output, versioning, eval gates, cost, and the Instruction Boundary / five-layer triage doctrine. Chisel owns the *wording of a supplied prompt* and consumes that doctrine by reference rather than restating it. Measured functional overlap ≈ 24%, under the 30% confirmation threshold.
- **Consistency with existing repo positions**: role decomposition implements nexus's "never personality adoption" for user-supplied prompts; the ambiguity budget imports `AS-09 Over-Specified Process` and the Process Constraint Tiers so that eliminating every vague term is explicitly *not* the goal; the delete test reuses `_common/MECHANISM_SELECTION.md` § Admission.

**Routing:** new `PROMPT_SPEC` task type (`Chisel`) in `nexus/reference/routing-matrix.md` (95 task types); anchors added under *Specialist Skill Anchors* in `nexus/reference/signal-keywords.md`; a four-way disambiguation entry (Chisel / Oracle / Scribe / Attest) added to `nexus/reference/agent-disambiguation.md`; `_common/BOUNDARIES.md`, `compass/reference/catalog.md`, and `architect/reference/agent-categories.md` updated; added to the `ai-eval` Skill Pack. Registered as a task type rather than a Nexus Recipe — it is a single-agent route with no chain template, like `PRIORITIZE` (Rank) or brainstorming (Riff).

### Added — Apple platform coverage: `dock` skill + perf/design-trend references (2026-07-25)

> **Superseded 2026-07-29 (`a9510248`).** `dock` was absorbed into `native` as the `macos`/`macdist` recipes and no longer exists as a standalone skill; `wield`, referenced below, was absorbed into `hearth` as `automate`. The `MACOS_NATIVE` routing chain no longer starts at `Dock`. The entry is kept verbatim as a record of what shipped on 2026-07-25 — see `_common/HARNESS_DEBT.md` § *A Record is not a derived asset*. Roster as of 2026-08-17: **123 skills**.

Closes three verified gaps in Apple-platform knowledge. Agent count 132 → 133.

- **New skill `dock`** (macOS native application development, 277-line SKILL.md + 15 references, ~3.9k lines total): SwiftUI for macOS + AppKit interop, scene/window architecture, menu bar Commands, document-based apps, NavigationSplitView layout, drag & drop / pasteboard / Services, App Sandbox + entitlements, distribution (App Store vs Developer ID, notarization, Sparkle), XPC / SMAppService helpers, Mac HIG + Liquid Glass on macOS Tahoe 26, and the Catalyst-vs-native decision. Boundary: `dock` **builds** Mac apps; `wield` **automates existing** Mac apps via AppleScript/JXA — zero functional overlap.
- **`native/reference/apple-perf.md`** (324 lines): Apple-platform performance measurement — Instruments template decision table, SwiftUI render perf, launch time, hitches, memory, concurrency cost, MetricKit/`os_signpost` field telemetry, CI perf budgets. Resolves the dangling pointer in `bolt/reference/swift-cheatsheet.md` §11, which claimed to defer SwiftUI perf to a Native reference that did not exist.
- **`vision/reference/apple-design-trends.md`** (266 lines): Apple design *direction* (as distinct from HIG's normative rules in `native/reference/ios-hig.md`) — the Liquid Glass era and its tasteful-vs-wrong uses, 6 direction archetypes, Apple Design Award pattern analysis (2025/2026 winners, multi-source verified), macOS-specific direction, cross-platform coherence, and a durability test.

**Routing:** new `MACOS_NATIVE` task type (`Dock → Radar → Vitrine → Launch`) in `nexus/reference/routing-matrix.md` (99 task types); macOS anchors added to `nexus/reference/signal-keywords.md` (§ renamed *Mobile Native Anchors* → *Native App Anchors (mobile + macOS desktop)*); `mobile` Skill Pack extended to native-app scope with `dock` + `wield` (pack name kept for `mobile-dev` profile compatibility).

### Changed — Anthropic Agent Skills official-spec alignment (2026-06-06)

- **Directory convention**: `references/` (plural) → `reference/` (singular) across all 121 skill folders. Matches Anthropic official example layout. 5,048 path references updated across 375 .md files.
- **Frontmatter `description`**: All 124 SKILL.md `description` fields rewritten to start with a gerund (`-ing` form) per official best-practices for model-invoked discovery. Third-person voice and exclusion rules preserved.

### Changed — 9 skill renames for world-view consistency

Non-metaphor / weak-metaphor names replaced with single-word metaphors that fit the established abstract-1-word convention:

| Old → New | Rationale |
|---|---|
| `researcher` → `field` | role name → fieldwork metaphor |
| `navigator` → `vector` | direct descriptor → directional intent |
| `showcase` → `vitrine` | verb compound → display case |
| `retain` → `bond` | English verb → relationship metaphor |
| `comply` → `oath` | English verb → commitment |
| `mentor` → `agora` | role name → learning marketplace |
| `husk` → `cull` | weak fit → selective eradication |
| `lure` → `bazaar` | manipulative → marketplace orchestration |
| `spider` → `trawl` | industry literal → sweep metaphor |

Git history preserved via `git mv`; all cross-references (PascalCase / paths / backticks / chain-DSL delimiters) updated. Tier 2 high-collision names (`schema` / `stream` / `growth` / `palette` / `pixel`) intentionally left as-is to avoid technical-term collisions.

### Changed — Nexus Recipe refinements

- `venture` Recipe row removed; alias only (≡ `package domain=startup`)
- `bug` / `feature` / `refactor` / `optimize` chains surface conditional steps inline (`Sherpa?`, `Muse?`, `Radar?`, `Bolt (code) / Tuner (DB)` branch)
- Hidden ~78 `classify`-only task types now explicitly documented in SKILL.md
- Chain reference Source-of-Truth hierarchy declared in Routing Quick Start
- 4 orphaned `.mmd` flow diagrams linked from corresponding recipe files

### Added

#### New Agents
- **Attest** - 仕様適合検証エージェント。仕様書から受入基準を抽出し、BDDシナリオを生成し、実装が仕様通りか敵対的に検証。CERTIFIED/CONDITIONAL/REJECTED判定を発行。5つのリファレンス（criteria-extraction, verification-methods, bdd-generation, compliance-report, adversarial-probing）を含む
- **Levy** - 日本の確定申告（所得税）をガイドするドメイン知識エージェント。所得分類・控除最適化・税額計算・e-Tax手順をフリーランス/副業サラリーマン向けに解説
- **Helm** - 財務・市場・競合データから短期/中期/長期の経営シミュレーションを実施する経営戦略特化エージェント（SWOT/PESTLE/Porter分析、シナリオプランニング）
- **Pipe** - GHAワークフロー専門エージェント（トリガー戦略、セキュリティ強化、PR自動化、Reusable Workflow設計）
- **Aether** - AITuber（AI VTuber）システムの企画から実装・運用までを一貫支援するフルスタック・オーケストレーター
- **Oracle** - AI/ML設計・評価専門エージェント（プロンプトエンジニアリング、RAG設計、LLMアプリパターン）
- **Beacon** - 可観測性・信頼性エンジニアリング専門エージェント（SLO/SLI設計、分散トレーシング）
- **Siege** - 負荷テスト・カオスエンジニアリング・レジリエンス検証専門エージェント
- **Prose** - ユーザー向けテキスト専門エージェント（マイクロコピー、エラーメッセージ、ボイス＆トーン設計）
- **Latch** - Claude Codeフック管理エージェント（PreToolUse/PostToolUse等のイベントシステム）
- **Relay** - メッセージング統合・Bot開発・リアルタイム通信の設計＋実装エージェント
- **Void** - 引き算設計エージェント。YAGNI検証、スコープカット、複雑性削減提案
- **Totem** - プロジェクトDNAプロファイラー。8次元の文化分析、逸脱検出、オンボーディングガイド
- **Matrix** - ユニバーサル組み合わせ分析エージェント。多次元軸の組み合わせ爆発を制御し、最小カバレッジセット選定・優先順位付けを担当
- **Compass** - 戦略実行モニタリング・前提条件監視・OKRカスケード。Helmのロードマップを受け取りKPI乖離を追跡
- **Refract** - 3軸（視野・視座・視点）リフレーミングエージェント。問題やアイデアを回転させ新たな洞察を生成
- **Darwin** - エコシステム自己進化オーケストレーター。プロジェクトライフサイクル検出、エージェント関連性評価、横断的知識統合

### Enhanced
- **Nexus** - 19種類のルーティングコマンドと42種類のチェーンテンプレートを追加。エージェント重複ペアの曖昧性解消ガイドも追加
- **Orbit** - Gemini TTSによるイテレーション通知（Pattern D）、スクリプト生成機能、ブランチ分離戦略、ループランナー防御パターン・リカバリ拡張、Executor Engine CLI参照、全スクリプトテンプレート拡張、macOS互換性修正
- **Guardian** - Squash最適化エンジン追加（スコアリング、グルーピング、メッセージ合成）
- **Sigil** - `.agents/skills/` サポート追加でポータブルなスキル配置が可能に
- **Bard** - エンジン・エゴアーキテクチャに刷新（Codex/Gemini/Claude各エンジンが固有の声で語る）
- **Cast** - SPEAKモード追加、Google Cloud TTSを第三のエンジンとして統合
- **Titan** - build-firstアプローチ強制。スコープ適応型チェーン、統合プロトコル・自律検証・実行ブートストラップを追加
- **Scaffold** - Terraformオペレーション、コンプライアンス、FinOps参照ドキュメントを追加
- **Hearth** - SKILL.mdと参照ドキュメントを拡充
- **Zen** - 防御的過剰検出パターンを追加
- **Grove/Sweep** - メンテナンスモード、インラインしきい値、クロススキルハンドオフパイプラインを追加
- **Void** - コード以外の全ドメイン（機能・プロセス・ドキュメント・設計・仕様・依存・設定）への引き算フレームワーク汎化
- **Voyager, Vector, Sketch** - 各SKILL.mdを包括的に改善（グレードA相当）
- **Levy** - Interaction Triggers追加（6トリガー+YAMLテンプレート）、Principles番号付きリスト化、Quick Decision判定テーブル2種追加（申告要否・事業所得vs雑所得）

### Changed
- 全エージェントのSKILL.mdを原則中心設計で最適化（コンテキスト削減、28〜91%圧縮）
- 38 SKILL.mdファイルのテンプレート一貫性を強制
- エコシステムへのPipe/Relay/Aether/Oracle/Beacon/Siege/Prose統合（Nexus, Architect, Gearのルーティング更新）
- Titanをbuild-firstエンジンとしてリビルド、参照整理

## [1.0.0] - 2025-01-15

### Added

#### New Agents
- **Artisan** - フロントエンド本番実装の職人（React/Vue/Svelte、Hooks、状態管理）
- **Vitrine** - Storybookストーリー作成・カタログ管理・Visual Regression連携
- **Vision** - クリエイティブディレクション・Design System構築
- **Probe** - セキュリティ動的テスト（DAST）・ペネトレーションテスト
- **Tuner** - DBパフォーマンス最適化・EXPLAIN ANALYZE分析
- **Field** - ユーザーリサーチ設計・インタビューガイド作成
- **Voyager** - E2Eテスト専門（Playwright/Cypress）
- **Judge** - codex reviewによるコードレビュー・PRレビュー自動化・AI幻覚検出
- **Anvil** - Terminal UI構築・CLI開発支援

#### Features
- **AUTORUN_FULL mode** - ガードレール付き完全自動実行モード
- 40種類の専門エージェント体制
- 全エージェントの使用例を完備
- タスクタイプ別チェーンテンプレート（11カテゴリ、41テンプレート）

### Enhanced
- **Vision** - 2025-2026デザイントレンド、AI設計ツール統合（Figma AI、v0、Claude）
- **Artisan** - Vue 3 Composition API、Svelte 5 Runes、スタイリング戦略ガイド
- **Vitrine** - Storybook 8対応、MDX 3ドキュメント、Figma連携
- **Builder** - TDD、Event Sourcing、CQRS、Forgeからの自動引き継ぎ

### Changed
- AUTORUN_FULLをデフォルトモードに設定
- プラットフォーム非依存に対応（Claude Code、Codex CLI、Gemini CLI等）
- エージェント境界定義の明確化（Bolt vs Tuner、Schema vs Tuner等）

### Removed
- **Roadmap** - PM向け機能のため削除
- **Insight** - Spark/Scoutに統合
- **Lens** - Canvas/Showcaseに統合
- **Fixture** - Builder/Radarに統合

## [0.9.0] - 2025-01-08

### Added
- Initial release with 35 agents
- Nexus orchestrator with AUTORUN/GUIDED modes
- Basic agent collaboration framework
- Hub & Spoke architecture

---

## Agent Categories

| Category | Count | Agents |
|----------|-------|--------|
| Orchestration | 8 | Nexus, Sherpa, Architect, Rally, Titan, Sigil, Orbit, Darwin |
| Research & Planning | 10 | Scout, Ripple, Spark, Compete, Voice, Field, Trace, Canon, Lens, Cast |
| Decision & Strategy | 3 | Magi, Helm, Accord |
| Git/PR Management | 4 | Guardian, Harvest, Launch, Trail |
| Quality Assurance | 10 | Radar, Voyager, Sentinel, Probe, Judge, Zen, Sweep, Siege, Void, Attest |
| Implementation | 3 | Builder, Artisan, Forge |
| AI/ML | 1 | Oracle |
| Performance | 2 | Bolt, Tuner |
| Observability/SRE | 2 | Beacon, Mend |
| UI/UX | 8 | Vision, Palette, Muse, Flow, Echo, Vitrine, Prose, Frame |
| Documentation | 3 | Scribe, Quill, Morph |
| Visualization | 2 | Canvas, Sketch |
| Architecture | 4 | Atlas, Horizon, Gateway, Grove |
| Communication | 1 | Relay |
| Data | 2 | Schema, Stream |
| DevOps | 6 | Anvil, Gear, Scaffold, Hearth, Latch, Pipe |
| i18n | 1 | Polyglot |
| Growth | 2 | Growth, Bond |
| Analytics | 3 | Pulse, Experiment, Matrix |
| Operations | 1 | Triage |
| Browser Automation | 2 | Vector, Director |
| **Total** | **78** | |
