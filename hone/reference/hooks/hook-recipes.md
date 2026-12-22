# Hook Recipes

Purpose: Read this when you need a proven hook pattern, recipe ID, or stack-specific recipe combination.

For canonical matcher syntax, exit-code semantics, output schemas, and event contracts, see `hook-system.md` (§ Matcher Patterns, § Exit Codes, § Output Format, § Event Catalog). This file only references those rules and shows recipe-specific implementations.

## Contents

- [Recipe catalog](#recipe-catalog)
- [Security recipes](#security-recipes)
- [Quality recipes](#quality-recipes)
- [Context and workflow recipes](#context-and-workflow-recipes)
- [Tech stack sets](#tech-stack-sets)
- [Combining recipes](#combining-recipes)

## Recipe Catalog

| ID | Event | Matcher | Type | Use |
|----|-------|---------|------|-----|
| `S1` | `PreToolUse` | `Write|Edit` | `prompt` | Block writes to sensitive paths |
| `S2` | `PreToolUse` | `Bash` | `prompt` | Guard dangerous shell commands |
| `S3` | `PreToolUse` | `Write|Edit` | `command` | Detect secrets before file writes |
| `S4` | `PreToolUse` | `mcp__.*__delete.*` | `command` | Confirm risky MCP deletions |
| `Q1` | `Stop` | — | `prompt` | Require tests before stopping |
| `Q2` | `PostToolUse` | `Write|Edit` | `command` | Run linter after edits |
| `Q3` | `Stop` | — | `command` | Enforce a type-check gate |
| `Q4` | `Stop` | — | `prompt` | Require a successful build |
| `C1` | `SessionStart` | `*` | `command` | Detect project type and load context |
| `C2` | `PreCompact` | `*` | `command` | Preserve critical context before compaction |
| `W1` | `Notification` | `*` | `command` | Log notifications |
| `W2` | `PreToolUse` | `Bash` | `command` | Enable temporary strict mode via flag file |
| `W3` | `SessionStart` / `SessionEnd` | `*` | `command` | Keep a session audit trail |

Prompt hooks receive the event JSON through `$ARGUMENTS` and answer `{"ok": true}` or `{"ok": false, "reason": "..."}`. They cannot return `ask`; use a command hook for that. On `PreToolUse`, `ok: false` also ends the turn unless `continueOnBlock` is `true`.

## Security Recipes

### `S1`: File Write Security Validation

Use when writes must avoid system directories, `.env`, credentials, or traversal.

```json
{
  "PreToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Tool call: $ARGUMENTS. Check tool_input.file_path: 1) Not in /etc or system directories 2) Not .env, credentials, or key files 3) Path does not contain .. traversal 4) Not overwriting critical config without reason. Return ok false with the reason if any check fails, otherwise ok true.",
          "continueOnBlock": true,
          "timeout": 15
        }
      ]
    }
  ]
}
```

### `S2`: Bash Command Safety Validation

This is the most common safety recipe and must remain easy to discover.

```json
{
  "PreToolUse": [
    {
      "matcher": "Bash",
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Tool call: $ARGUMENTS. Check tool_input.command for: 1) rm -rf with broad paths 2) Destructive database commands 3) chmod 777 4) Network operations to unknown hosts 5) Package installs from untrusted sources. Return ok false with the reason if any is present, otherwise ok true.",
          "continueOnBlock": true,
          "timeout": 15
        }
      ]
    }
  ]
}
```

### `S3`: Secret Leak Prevention

Keep this example because it is the canonical `exit 2` pattern: the plain-text reason goes to stderr.

```json
{
  "PreToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/check-secrets.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

```bash
#!/bin/bash
set -uo pipefail
input=$(cat)
content=$(echo "$input" | jq -r '.tool_input.content // .tool_input.new_string // empty')

if [ -n "$content" ] && echo "$content" | grep -qiE '(api[_-]?key|password|secret|token|private[_-]?key)\s*[:=]\s*["\x27]?[A-Za-z0-9+/]{20,}'; then
  echo "Potential secret detected in content. Remove secrets before writing." >&2
  exit 2
fi

exit 0
```

### `S4`: MCP Delete Operation Guard

```json
{
  "PreToolUse": [
    {
      "matcher": "mcp__.*__delete.*",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/ask-mcp-delete.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

```bash
#!/bin/bash
jq '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",
  permissionDecisionReason:"MCP deletion (\(.tool_name)): confirm intent, reversibility, and backups."}}'
```

## Quality Recipes

`Stop` ignores matchers, so these recipes omit `matcher`. A `Stop` gate that blocks makes Claude continue. Command gates exit 0 when `stop_hook_active` is `true`; Claude Code ends the turn after 8 consecutive continuations with no tool call between them.

A prompt hook sees only the event JSON (`last_assistant_message` included), not the transcript. Use a command hook (`Q3`) when the check must be proven by running it.

### `Q1`: Test Execution Enforcement

Keep this as the default `Stop` quality gate.

```json
{
  "Stop": [
    {
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Event: $ARGUMENTS. If last_assistant_message says that code was modified but reports no test run after the change, return ok false with the reason. Otherwise return ok true.",
          "timeout": 30
        }
      ]
    }
  ]
}
```

### `Q2`: Auto Lint After Edit

```json
{
  "PostToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/auto-lint.sh",
          "timeout": 30
        }
      ]
    }
  ]
}
```

Use a file-extension switch inside the script so the hook exits quickly for unsupported files.

### `Q3`: Type Check Enforcement

```json
{
  "Stop": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/check-types.sh",
          "timeout": 60
        }
      ]
    }
  ]
}
```

Use when the project has a deterministic type-check command.

### `Q4`: Build Verification

```json
{
  "Stop": [
    {
      "hooks": [
        {
          "type": "prompt",
          "prompt": "Event: $ARGUMENTS. If last_assistant_message says that code was modified but reports no successful build after the change, return ok false and request a build. Otherwise return ok true.",
          "timeout": 30
        }
      ]
    }
  ]
}
```

## Context and Workflow Recipes

### `C1`: Project Context Auto-Load

This is the canonical `SessionStart` context recipe and must stay discoverable.

```json
{
  "SessionStart": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/load-project-context.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

Use `$CLAUDE_ENV_FILE` to persist variables such as `PROJECT_TYPE` and package-manager hints.

### `C2`: PreCompact Critical Info Preservation

Keep this example because it directly affects context-preserving behavior. Plain stdout from `PreCompact` becomes summary instructions; `systemMessage` reaches only the user.

```json
{
  "PreCompact": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/preserve-context.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

```bash
#!/bin/bash
project_file="$CLAUDE_PROJECT_DIR/.agents/PROJECT.md"

if [ -f "$project_file" ]; then
  content=$(head -50 "$project_file")
  printf 'Preserve this project context through compaction:\n%s\n' "$content"
fi

exit 0
```

### `W1`: Notification Logging

```json
{
  "Notification": [
    {
      "matcher": "*",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/log-notification.sh",
          "timeout": 5
        }
      ]
    }
  ]
}
```

### `W2`: Temporary Hook via Flag File

Keep this example because it is the main reversible strict-mode pattern.

```json
{
  "PreToolUse": [
    {
      "matcher": "Bash",
      "hooks": [
        {
          "type": "command",
          "command": "bash ~/.claude/hooks/strict-bash-check.sh",
          "timeout": 10
        }
      ]
    }
  ]
}
```

```bash
#!/bin/bash
FLAG_FILE="$CLAUDE_PROJECT_DIR/.enable-strict-validation"

if [ ! -f "$FLAG_FILE" ]; then
  exit 0
fi

input=$(cat)
command=$(echo "$input" | jq -r '.tool_input.command // empty')

if echo "$command" | grep -qE '\brm\b'; then
  echo "Strict mode: rm commands blocked. Remove .enable-strict-validation to disable." >&2
  exit 2
fi

exit 0
```

Usage:

The script reads the flag on every call, so a change applies at once.

```bash
touch .enable-strict-validation
rm .enable-strict-validation
```

### `W3`: Session Audit Trail

Use paired `SessionStart` and `SessionEnd` command hooks to append session start/end lines to a shared log.

## Tech Stack Sets

Use stack sets as combinations of recipe IDs plus one or two stack-specific checks instead of copying large JSON blocks.

| Stack | Start with | Add these stack-specific checks |
|-------|------------|---------------------------------|
| Node.js / TypeScript | `C1 + S1 + S2 + Q1 + Q2 + Q4` | Guard `node_modules` and `dist`, avoid unsafe `npm publish`, add `Q3` for type-checking |
| Go | `C1 + S1 + Q2 + Q4` | Prevent `vendor/` edits, run `gofmt`, verify `go build`, `go test`, and `go vet` |
| Rust | `C1 + S1 + Q2 + Q4` | Avoid direct `Cargo.lock` edits, run `rustfmt`, verify `cargo check`, `cargo test`, and `clippy` |
| Python | `C1 + S1 + S2 + Q1 + Q2 + Q4` | Guard `.env`, `venv`, and `__pycache__`, run `ruff`, and verify `pytest` plus optional `mypy` |

## Combining Recipes

- Merge recipes by concatenating matcher groups under the same event.
- Keep recipe comments or IDs in the config so the purpose stays discoverable.
- Start with `1-2` recipes and add more gradually.
- Too many hooks can slow the workflow or create false positives.


---

# Per-Recipe Behavior Depth

Referenced from `SKILL.md` -> Subcommand Dispatch.

Per-Recipe behavior depth is documented in the inline sections below. Recipes with a `Read First` reference follow that reference for full contracts.

### `configure` — Default hook configuration flow

Full SCAN → PROPOSE → IMPLEMENT run. `settings.json` backup required. Validate the JSON syntax, then confirm the hook in `/hooks`; edits normally load live, so restart only when it does not appear.

### `debug` — Diagnose existing hook issues

Check `/hooks` → run `claude --debug` → manual stdin test. Validate timeout, exit code, and stdout/stderr mixing in order.

### `pretool` — PreToolUse specialization

Choose `permissionDecision` (`allow` / `deny` / `ask` / `defer`). Block with `exit 2`. Emit nothing when the hook has no opinion; `allow` skips the permission prompt. `updatedInput` replaces the whole input and pairs with `allow` or `ask`. `defer` works in `-p` mode only.

### `posttool` — PostToolUse specialization

The tool has already run, so nothing can be prevented. `decision: "block"` with `reason` gives Claude feedback; `additionalContext` adds context. Can background with `async: true`.

### `notification` — Notification event hook

Read `reference/hooks/notification-hook.md` first. Branch on `notification_type` via the matcher to route to terminal-notifier / Slack / Discord / desktop sinks. Apply dedup windows, prefer `async: true`, gate time-based rules with session start time.

### `sessionstart` — SessionStart event hook

Read `reference/hooks/sessionstart-hook.md` first. Fires on session start and after `/clear` / `/compact`. Stdout injects into next turn's context (keep <~10K tokens). Offload heavy work to cron + `~/.cache/`; the hook itself should be a lazy `cat`. It cannot block startup: `exit 2` only shows stderr to the user.

### `security` — PreToolUse security guard

Read `reference/hooks/security-guard-hook.md` first. Use `permissionDecision: deny` for dangerous Bash (`rm -rf /`, `chmod -R 777`, force-push to main), sensitive-file Write/Edit (`.env`, `id_rsa`, `*.pem`), secret-regex matches (use `updatedInput` to redact), and MCP tool ACL via `HONE_BLOCKED_MCP_TOOLS`. In `CI=true`, promote interactive denies to auto-deny.

### `quarantine` — Distribution-side skill/plugin/MCP guard

Read `reference/hooks/skill-quarantine-hook.md` first. Guards the **distribution side** (vs `security`'s runtime side). Three baselines: SessionStart sha256 drift vs `.chain-manifest.json`, PreToolUse `Bash` deny on `claudemarketplaces.com` installs unless `CLAUDE_PLUGIN_INSTALL_ACK=1`, SessionStart MCP tool-description pinning to detect rug-pulls. Pairs with the `chain` agent. Defense against SkillJect, Unicode Tag, Shai-Hulud-class attacks.

### `claudemd-update` — Stop hook CLAUDE.md proposer

Read `reference/hooks/claude-md-update-proposer.md` first. Stop hook extracting "should have known" candidates to `.claude/proposals/`. Always `exit 0`, never block (advisory only). Filters out linter-duplicates, single-anecdote observations, rules better expressed as hooks. Pair with Hone when 3+ proposals accumulate.

### `skill-telemetry` — PreToolUse skill-usage logger

Read `reference/hooks/skill-usage-telemetry.md` first. PreToolUse hook on the `Skill` matcher appending `{ts, skill, session, cwd}` JSONL to `${CLAUDE_PLUGIN_DATA:-$HOME/.claude}/telemetry/skill-usage.jsonl`. Always `async: true` + `exit 0` (monitoring, never enforcement). No `tool_input` capture (PII risk). Provides Darwin/Prune/Gauge/Lore with usage signals. Pattern source: Anthropic "Lessons from Building Claude Code".

