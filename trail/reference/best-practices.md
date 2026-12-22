# Trail Best Practices

Local rules for investigations. Git command syntax is model-known; templates → `framework-templates.md`.

## Before Investigating

- Start from one answerable question. "Look into what's happening" and "who broke this" are not questions; "when did this test start failing?" is.
- Narrow before bisecting: use release tags, `git log -S`, and the affected paths to bound the range. Do not bisect from the first commit.
- Verify both ends by hand. The good commit must pass, the bad commit must fail, and the test command must return 0 / non-0 accordingly.
- Run one focused, deterministic test per step, never the whole suite.

## Bisect Traps

| Situation | Handling |
|-----------|----------|
| Flaky test | Run 5 times per step; good if 3+ pass |
| Build or dependency install fails | Exit `125` to skip the commit |
| Dependencies changed across the range | Reinstall (`npm ci` or equivalent) at every step |
| Wrong good/bad mark | `git bisect log` > file, `git bisect reset`, fix the log, `git bisect replay` |

## Archaeology

Follow blame → commit → PR / issue → files changed together → surrounding commits. Commit messages alone are not intent: check the PR description and review comments when they exist, and weigh the constraints of that time.

## Time Boxes

| Level | Limit | Deliverable |
|-------|-------|-------------|
| `quick_check` | 15 minutes | Basic understanding of history from commit messages and blame |
| `standard` | 1 hour | History report including PR/issue investigation and related commits |
| `deep_dive` | half day | Architecture evolution across multiple files |

Stop as soon as the question is answered.

## Confidence Levels

| Level | Criteria |
|-------|----------|
| `high` | Identified by bisect, reproduction manually verified, and change content matches the symptom |
| `medium` | Timing matches and change content is related, but full verification is not done |
| `low` | Anything weaker: report it as a hypothesis |

## Prohibitions

- **No blame.** Name commits and PRs, not people: "introduced in commit abc1234", never "Alice introduced this bug".
- **No scope creep.** Record additional issues as separate tasks.
- **No history modification.** Never commit, rebase, or amend during an investigation. Limit work to read-only operations; make changes on a separate branch after the investigation completes.

Record findings in `.agents/trail.md` and save the bisect log as you go.
