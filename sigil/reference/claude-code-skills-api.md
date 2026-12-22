# Claude Code Skills API Reference

Purpose: load this when a generated skill needs Claude Code-specific metadata, dynamic context injection, tool permissions, or routing-sensitive `description` tuning.

Verified against the [Claude Code skills reference](https://code.claude.com/docs/en/skills) on 2026-12-22. Re-check that page before using a field not listed here.

## Contents

1. Frontmatter fields
2. Dynamic context injection
3. Arguments
4. Placement and precedence
5. `description` tuning
6. `context: fork`
7. Tool permissions
8. Invocation control

## Frontmatter Fields

Claude Code requires no field and recommends `description`. Sigil still requires `name` and `description` on every generated skill (`skill-templates.md`).

| Field | Default | Use when |
|-------|---------|----------|
| `name` | directory name | always set; matches the directory |
| `description` | first body line | always set; the routing signal |
| `when_to_use` | — | extra trigger phrases; shares the listing cap with `description` |
| `argument-hint` | — | the slash command needs a visible placeholder |
| `arguments` | — | positional arguments need names (`$name`) |
| `disable-model-invocation` | `false` | only the user may start the skill |
| `user-invocable` | `true` | set `false` when only Claude should start it |
| `allowed-tools` | — | the skill should not prompt for these tools |
| `disallowed-tools` | — | the skill must not use these tools |
| `model` / `effort` | session values | the skill needs a different model or effort |
| `context` | inline | `fork` runs the skill in a subagent |
| `agent` | `general-purpose` | subagent type for `context: fork` (a name, not a boolean) |
| `background` | `true` | with `fork`, set `false` to wait for the result in the same turn |
| `paths` | — | globs that activate the skill for matching files |
| `hooks` | — | hooks that apply while the skill is active |

## Dynamic Context Injection

Use shell output only when the generated skill genuinely needs runtime state:

```markdown
Current branch: !`git branch --show-current`
```

Rules:
- Commands run while the skill renders, before Claude sees it, and never prompt for permission. Use only trusted, read-only commands.
- **A failed command aborts the whole invocation.** Append `|| true` when a non-zero exit is acceptable.
- The inline form works only at the start of a line or after whitespace.
- `PreToolUse` hooks do not fire for these commands.
- Slow commands delay the skill.

## Arguments

| Variable | Meaning |
|----------|---------|
| `$ARGUMENTS` | full user argument string |
| `$ARGUMENTS[N]`, `$N` | argument by **0-based** index: `$0` is the first argument |
| `$name` | argument named in `arguments` |
| `${CLAUDE_SKILL_DIR}` | directory that holds the skill's `SKILL.md` |

Multi-word values need shell-style quotes. Write a literal dollar sign as `\$1.00`.

```markdown
---
name: review-pr
description: [one Japanese sentence for the PR review workflow]
argument-hint: "<PR-number>"
---

Review PR #$0.
!`gh pr view $0 --json title,body,files`
```

## Placement and Precedence

Same-name conflicts resolve enterprise over personal (`~/.claude/skills/`) over project (`.claude/skills/`). A user-wide skill therefore hides a project skill of the same name: check `~/.claude/skills/` before naming one. Plugin skills are namespaced (`/plugin:skill`), and a nested skill (`<subdir>/.claude/skills/`) that clashes gets a directory-qualified name.

Sigil must also mirror the same structure into `.agents/skills/`.

## `description` Tuning

- Put the key use case first. The listing truncates `description` plus `when_to_use` at 1,536 characters; the portable skill spec caps `description` at 1,024.
- Aim for `1-3` sentences, roughly `50-150` characters when possible.
- Cover the trigger words a user would type, add exclusions, and state what separates it from nearby skills.
- Keep the description in Japanese for Claude-style project skills unless project conventions clearly require otherwise.

## `context: fork`

The skill body becomes the prompt of a new subagent that does not see the conversation. Use it for long-running analysis with explicit instructions; a rules-only skill gives the subagent nothing to do.

```yaml
---
name: long-analysis
description: [one Japanese sentence for large-codebase analysis]
context: fork
agent: Explore
---
```

## Tool Permissions

`allowed-tools` **is not a sandbox**: it pre-approves the listed tools, and every other tool stays available under the user's normal permissions. To restrict a skill, use `disallowed-tools`, or a subagent type with a limited tool set.

```yaml
# Read-only skill
allowed-tools: Read Glob Grep
disallowed-tools: Edit Write NotebookEdit Bash
```

Grant the narrowest pattern that works, for example `Bash(gh pr view *)` rather than `Bash`.

## Invocation Control

`disable-model-invocation: true` hides the skill from Claude: its description leaves the context, and Claude cannot start it. Use it for workflows with side effects that the user must trigger, such as deploys. Do not set it on a skill that should activate by itself.
