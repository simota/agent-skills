# Claude Code Hook System Reference

Purpose: Read this when selecting a hook event, deciding between `prompt` and `command`, editing `settings.json`, or validating hook I/O and lifecycle rules.

## Contents

- [Configuration formats](#configuration-formats)
- [Event catalog](#event-catalog)
- [Hook types](#hook-types)
- [Matcher patterns](#matcher-patterns)
- [Input format](#input-format)
- [Output format](#output-format)
- [Environment variables](#environment-variables)
- [Lifecycle constraints](#lifecycle-constraints)

## Configuration Formats

Hone primarily manages the end-user `settings.json` format.

| Format | Location | Use |
|--------|----------|-----|
| `settings.json` | `~/.claude/settings.json` | Primary end-user hook configuration |
| `hooks.json` | `hooks/hooks.json` | Plugin-oriented configuration under a `{"hooks": {...}}` wrapper |

### `settings.json` Shape

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/validate-bash.sh",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

Structure rules:

- `hooks` lives at the top level.
- Each event key maps to an array of matcher groups.
- Each matcher group has `hooks` and an optional `matcher`.
- Each hook has `type`, the field that its type requires, and an optional `timeout` in seconds.

## Event Catalog

Full lifecycle table (timing, matcher, block-capable, hook-type support, primary use) → `reference/hooks/event-catalog.md`. Always consult it before choosing an event.

### Event-Specific Contracts

| Event | Input beyond the common fields | Special output behavior |
|-------|-----------------------|-------------------------|
| `PreToolUse` | `tool_name`, `tool_input`, `tool_use_id` | `hookSpecificOutput.permissionDecision`, `updatedInput`, `additionalContext` |
| `PostToolUse` | `tool_name`, `tool_input`, `tool_response`, `tool_use_id` | `decision: "block"` adds the reason next to the result; the tool already ran |
| `UserPromptSubmit` | `prompt` | `decision: "block"` rejects the prompt; plain stdout becomes context |
| `Stop`, `SubagentStop` | `stop_hook_active`, `last_assistant_message` | `decision: "block"` makes the agent continue |
| `SessionStart` | `source` | Cannot block; plain stdout becomes context; may write to `$CLAUDE_ENV_FILE` |
| `PreCompact` | `trigger`, `custom_instructions` | Can block; plain stdout becomes summary instructions |
| `Notification` | `message`, `title`, `notification_type` | None |
| `PermissionRequest` | `tool_name`, `tool_input`, `permission_suggestions` | `hookSpecificOutput.decision.behavior`; exit 2 is not a decision |
| `SubagentStart` | `agent_id`, `agent_type` | `additionalContext` |

### `PreToolUse` Decision

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "Explanation for Claude"
  }
}
```

Values: `allow`, `deny`, `ask`, `defer`. `allow` skips the user's permission prompt. For "no opinion", exit 0 with no output. `updatedInput` replaces the whole input object.

### `Stop` / `SubagentStop` Decision

```json
{
  "decision": "block",
  "reason": "What is still missing"
}
```

`"block"` is the only value; omit `decision` to let the agent stop. Check `stop_hook_active` to avoid a loop. Claude Code ends the turn after 8 consecutive continuations with no tool call between them.

## Hook Types

Default timeouts and selection rules → [Hook Contract](#hook-contract-full). Event support → `event-catalog.md`.

### `prompt`

```json
{
  "type": "prompt",
  "prompt": "Evaluate whether this tool use is appropriate: $ARGUMENTS",
  "timeout": 30
}
```

The model answers `{"ok": true}` or `{"ok": false, "reason": "..."}`. On `PreToolUse` and `PostToolUse`, `ok: false` ends the turn unless `continueOnBlock` is `true`.

### `command`

```json
{
  "type": "command",
  "command": "bash /path/to/script.sh",
  "timeout": 60
}
```

## Matcher Patterns

| Pattern | Example | Use |
|---------|---------|-----|
| Exact | `"Write"` | One tool only |
| OR | `"Read|Write|Edit"` | Small explicit tool family |
| Wildcard | `"*"` | Everything |
| Regex | `"mcp__.*__delete.*"` | Tool families such as MCP delete operations |

Common examples:

| Matcher | Matches |
|---------|---------|
| `"Write"` | `Write` only |
| `"Write|Edit"` | `Write` or `Edit` |
| `"Bash"` | `Bash` only |
| `"mcp__.*"` | All MCP tools |
| `"mcp__memory__.*"` | One MCP server; a bare `mcp__memory` matches nothing |
| `"mcp__.*__delete.*"` | MCP delete operations |
| `"*"` | All tools or all events |

Matchers are case-sensitive. A value made only of letters, digits, `_`, `-`, spaces, commas, and `|` is an exact name or list. Any other character makes it an unanchored JavaScript regex: use `^...$` for a whole-name match.

## Input Format

All hooks receive JSON on stdin with common fields:

```json
{
  "session_id": "abc123",
  "transcript_path": "/path/to/transcript.jsonl",
  "cwd": "/current/working/dir",
  "permission_mode": "default",
  "hook_event_name": "PreToolUse"
}
```

## Output Format

### Standard Output

```json
{
  "continue": true,
  "systemMessage": "Warning for the user"
}
```

Output fields:

- `continue`: `false` ends the turn; `stopReason` is shown to the user
- `systemMessage`: warning shown to the user
- `hookSpecificOutput.additionalContext` (with `hookEventName`): context for Claude; ignored at the top level

### Exit Codes

See [Hook Contract](#hook-contract-full).

## Environment Variables

| Variable | Description | Availability |
|----------|-------------|--------------|
| `$CLAUDE_PROJECT_DIR` | Project root path | All command hooks |
| `$CLAUDE_PLUGIN_ROOT`, `$CLAUDE_PLUGIN_DATA` | Plugin install and persistent data directories | Plugin hooks |
| `$CLAUDE_ENV_FILE` | File used to persist environment variables | `SessionStart`, `Setup`, `CwdChanged`, `FileChanged` |
| `$CLAUDE_CODE_REMOTE` | `"true"` in remote web sessions | All command hooks |

`SessionStart` can persist environment variables with:

```bash
echo "export PROJECT_TYPE=nodejs" >> "$CLAUDE_ENV_FILE"
```

## Lifecycle Constraints

### Load and Reload

- Edits to hooks in settings files are normally picked up live.
- After changes: edit -> verify with `/hooks` -> restart Claude Code only if the edit is missing.
- Interactive sessions run no settings hooks until the workspace is trusted. `-p` and SDK sessions treat the folder as trusted.

### Parallelism

- All matching hooks for an event run in parallel.
- Hooks do not see each other's output.
- Ordering is non-deterministic.
- Design hooks to be independent.

### Startup Validation

- Invalid JSON prevents loading.
- A missing script is a hook failure: the action proceeds unless `onFailure` is `"block"`.
- Syntax errors surface in `claude --debug`.
- Use `/hooks` to confirm the active configuration.

---

# Hook Contract (full)

Canonical detail for the Hook Contract summarized in `SKILL.md`.

### Hook Types

| Type | Best for | Default timeout | Supported events |
|------|----------|-----------------|-----------------|
| `command` | Fast deterministic checks, scripts, and external tools | `600s` | All events |
| `mcp_tool` | Call a tool on a configured MCP server | `600s` | All events except `Setup` |
| `prompt` | Context-aware or policy-heavy decisions | `30s` | Types **5** in `event-catalog.md`, plus `PermissionRequest` |
| `http` | External service integration, audit logging to remote endpoints | `600s` | All events except `SessionStart` and `Setup` |
| `agent` | Multi-turn verification requiring tool access and deep reasoning | `60s` | Types **5** in `event-catalog.md` (experimental) |

`UserPromptSubmit`, `Interrupt`, and the model-switch events default to `30s`; `SessionEnd` hooks share `1.5s` unless a longer `timeout` is set.

Selection guidance: Start with `command` hooks for formatting and linting, graduate to `prompt` hooks for security and policy decisions, use `agent` hooks only for deep verification requiring tool access. Prefer `command` for latency-sensitive paths (target ≤ 200ms per hook). Use `http` for external audit trails and webhook integrations. Command hooks do not consume token quota; prompt/agent hooks trigger model invocations that consume quota — reserve them for high-value decisions.

When multiple hooks on the same event return different decisions, the strictest wins: `deny > defer > ask > allow` for PreToolUse; `deny > allow` for PermissionRequest. A handler defined in more than one settings file runs once; plugin and skill copies run separately.

### Exit Codes

| Code | Meaning | Behavior |
|------|---------|----------|
| `0` | Success | JSON on stdout applies; with no output, no decision is made |
| `2` | Blocking error on events that can block | Stderr is the reason |
| Other | Non-blocking error | The action proceeds unless `onFailure` is `"block"` |

Hook output injected into context is capped at 10,000 characters; excess is saved to a file with a preview and path.

### Matcher Patterns

| Pattern | Example | Use |
|---------|---------|-----|
| Exact | `"Bash"` | One tool or event only |
| OR | `"Write|Edit"` | Small explicit set |
| Wildcard | `"*"` | All tools or all events |
| Regex | `"mcp__.*__delete.*"` | Family-wide matching such as MCP deletes |

Matchers are case-sensitive: `"write"` does not match `"Write"`.

### `settings.json` Structure

```text
settings.json
└── hooks
    └── Event[]
        └── { matcher, hooks[] }
            └── { type, prompt|command, timeout }
```

Structure rules:

- Edit only the top-level `hooks` section.
- Each event key maps to an array of matcher groups.
- Each matcher group contains a `hooks` array and, on events that support it, a `matcher` string.
- Validate with `jq . ~/.claude/settings.json` before finishing.

Hook sources (merged at runtime): `~/.claude/settings.json` (user), `.claude/settings.json` (project shared), `.claude/settings.local.json` (project local), managed policy settings (org-wide), plugin `hooks/hooks.json` (when enabled), skill/agent frontmatter (component lifetime). Hooks defined in skill/agent frontmatter are scoped to the component's lifetime and auto-cleaned up. Enterprise policy `allowManagedHooksOnly: true` blocks all non-managed hooks. `disableAllHooks: true` disables all hooks except managed ones; only managed settings can disable those.

### Common Hook Fields

| Field | Scope | Purpose |
|-------|-------|---------|
| `if` | Tool events | One permission rule as a filter (e.g., `"if": "Bash(rm *)"`). Best effort: enforce with permission rules, not with `if` |
| `async` | command | `true` runs the hook in background; its decisions have no effect |
| `asyncRewake` | command | Background hook whose `exit 2` wakes Claude |
| `onFailure` | command, http, mcp_tool | `"block"` blocks the action when the hook fails or times out (v2.1.295+; mcp_tool v2.1.328+) |
| `statusMessage` | All | Custom spinner text shown while hook runs |
| `once` | Skill frontmatter only | `true` removes the hook after its first successful run |
| `timeout` | All | Override default timeout in seconds |

### Command Hook Rules

- Read stdin exactly once.
- On `exit 2`, write the reason to stderr as plain text; JSON there is not parsed.
- On `exit 0`, stdout holds either one JSON object or nothing but plain text.
- Use `set -uo pipefail`; avoid `set -e`.
- Use PID-scoped temp files such as `/tmp/hook-state-$$`.
- Set explicit timeouts even when defaults would apply.

### Model-Based Gate Design

When a hook's decision cannot be expressed as a pattern (`security` / `quarantine` recipes reaching for an LLM judgment), copy the shipped auto-mode architecture rather than inventing one. Source: `anthropic.com/engineering/claude-code-auto-mode` (2026-03-25), measured FPR **0.4%** on 10,000 real actions, FNR **17%** on real overeager actions and **5.7%** on synthetic exfiltration.

| Principle | Rule |
|-----------|------|
| **Two-stage cascade** | Stage 1 = single-token classifier tuned to over-block (cheap, runs on every action). Stage 2 = chain-of-thought, invoked **only** on a Stage 1 flag. Never pay CoT latency on the common path. |
| **Starve the judge** | Feed the classifier the **user messages and the executable payload only**. Strip assistant messages, tool-call descriptions, and tool outputs. Anything the agent authored is an attack surface — it lets the agent argue its way past the gate. |
| **Tier before classify** | Tier 1 always-allow (reads, searches). Tier 2 auto-allow (in-project edits — version control is the undo). Tier 3 classify (shell, network, out-of-project paths, **subagent spawns**). Only Tier 3 pays for a model call. |
| **Denials are a tool result, not a crash** | Return the denial to the agent with "find a safer alternative". Then bound it: terminate the session at **3 consecutive** or **20 cumulative** denials and escalate to a human — an agent looping against a gate is a signal, not noise. |
| **Gate both directions on delegation** | Outbound: catch work that looks authorized inside the subagent but was never user-intended. Inbound: screen the subagent's result for injection before it re-enters the orchestrator's context. |

**Timing rule (`quarantine`).** Project-local config — `.claude/settings.json`, including its `hooks` block — must not be parsed until *after* the user's trust prompt is answered. Anthropic shipped this inverted and a repo could execute hook commands pre-consent. Any hook or tool that reads untrusted repo config inherits this ordering requirement. Related ordering bug: **resolve symlinks first, then validate containment** — "symlink resolution has to happen *before* path validation, not after, or a symlink inside an authorized folder can point outside and escape" (`anthropic.com/engineering/how-we-contain-claude`).

**Scope limit.** A hook is a *model-layer* control and never the sole defense. Environment controls (sandbox, egress policy) catch what a classifier misses: prompt-injection success is ~0.1% single-shot but **5-6% under 100 adaptive attempts**, and when the *user* is the one typing the hostile prompt, no intent-anchored classifier fires at all (credentials exfiltrated 24/25 times in Anthropic's own phishing test). Recommend sandboxing alongside any `security` hook — it independently removed 84% of permission prompts.



---

## Signal Keywords -> Recipe (full table)

For natural-language input without an explicit subcommand. Subcommand match wins if both apply. Signals not in the Recipes table map to a workflow focus or reference rather than a Recipe.

| Keywords | Maps to |
|----------|---------|
| `propose`, `design hook`, `what hook` | PROPOSE focus → `reference/hooks/hook-system.md` |
| `configure`, `add hook`, `settings.json` | `configure` |
| `debug`, `hook failing`, `hook slow`, `misfire`, `latency`, `hook performance` | `debug` |
| `pretool`, `updatedInput`, `modify input`, `rewrite`, `redact` | `pretool` |
| `posttool`, `async`, `background`, `non-blocking` | `posttool` |
| `notification`, `slack`, `discord`, `desktop alert` | `notification` |
| `session start`, `sessionstart`, `context injection`, `warm-up` | `sessionstart` |
| `security hook`, `block`, `deny`, `secret regex`, `mcp acl` | `security` |
| `quarantine`, `skill drift`, `plugin install gate`, `mcp rug-pull` | `quarantine` |
| `claudemd-update`, `claude.md proposer`, `should have known` | `claudemd-update` |
| `skill telemetry`, `skill usage`, `popular skill`, `under-trigger`, `usage log` | `skill-telemetry` |
| `quality gate`, `stop hook`, `completion gate` | Stop/SubagentStop → `reference/hooks/hook-recipes.md` |
| `webhook`, `http hook`, `audit log` | HTTP hook → `reference/hooks/hook-system.md` |
| `mcp governance`, `mcp audit` | MCP audit hook → `reference/hooks/hook-system.md` |
| `task hook`, `task naming` | TaskCreated/TaskCompleted → `reference/hooks/hook-system.md` |
| `config change`, `settings guard` | ConfigChange hook → `reference/hooks/hook-system.md` |
| `file watch`, `env change`, `reactive` | FileChanged/CwdChanged → `reference/hooks/hook-system.md` |
| `elicitation`, `mcp input`, `mcp prompt` | Elicitation/ElicitationResult → `reference/hooks/hook-system.md` |
| `worktree`, `git worktree` | WorktreeCreate/WorktreeRemove → `reference/hooks/hook-system.md` |
| `plugin hook`, `hooks.json` | Plugin hook → `reference/hooks/hook-system.md` |
| `conditional`, `if field`, `filter` | `if` field filtering → `reference/hooks/hook-system.md` |
| unclear hook request | PROPOSE focus → `reference/hooks/hook-system.md` |

