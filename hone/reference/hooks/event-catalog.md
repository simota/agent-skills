# Hook Event Catalog

Full event lifecycle table plus selection rules. Read when designing a hook and choosing between events, matchers, or hook types.

## Event Table

Source: [Claude Code hooks reference](https://code.claude.com/docs/en/hooks), 2026-12-22. Types: **5** = command, http, mcp_tool, prompt, agent. **3** = command, http, mcp_tool. A `—` matcher is silently ignored.

| Event | Timing | Matcher filters on | Block? | Types | Primary use |
|-------|--------|--------------------|--------|-------|-------------|
| `SessionStart` | Session begins or resumes | `startup`, `resume`, `clear`, `compact`, `fork` | No | command, mcp_tool | Context loading; environment via `CLAUDE_ENV_FILE` |
| `Setup` | `--init-only`, or `-p` with `--init` / `--maintenance` | `init`, `maintenance` | No | command | One-time preparation |
| `SessionEnd` | Session terminates | `clear`, `resume`, `logout`, `prompt_input_exit`, `other` | No | 3 | Cleanup and logging |
| `UserPromptSubmit` | Before a prompt is processed | — | Yes | 5 | Prompt validation or context injection |
| `UserPromptExpansion` | A typed command expands to a prompt | Command name | Yes | 5 | Command gating |
| `PreSkillShellCommand` | Before a skill's injected shell command | `Bash`, `PowerShell` | Yes | 3 | Guard skill-embedded commands |
| `PreToolUse` | Before tool execution | Tool name | Yes | 5 | Approval, denial, input modification |
| `PermissionRequest` | A permission prompt is about to show | Tool name | Decision JSON only; exit 2 is not a decision | 3 + prompt (`ok: false` does not deny) | Automated permission decisions |
| `PermissionDenied` | The auto-mode classifier denies a call | Tool name | No | 5 | Tell the model that it may retry |
| `PostToolUse` | After a tool succeeds | Tool name | No (feedback only) | 5 | Feedback, logging, output replacement |
| `PostToolUseFailure` | After a tool fails | Tool name | No | 5 | Failure context and retry guidance |
| `PostToolBatch` | After a parallel batch, before the next model call | — | Yes (stops the loop) | 5 | Batch-level checks |
| `Stop` | The main agent finishes a response | — | Yes (Claude continues) | 5 | Completion and quality gates |
| `StopFailure` | The turn ends on an API error | Error type (`rate_limit`, `authentication_failed`, `billing_error`, `server_error`, …) | No | 3 | Error logging |
| `Interrupt` | An interrupt ends the main turn | `user`, `session`, `system` | No | 3 | Interrupt logging |
| `SubagentStart` | A subagent is spawned or resumed | Agent type | No | 3 | Subagent context injection |
| `SubagentStop` | A subagent finishes | Agent type | Yes (subagent continues) | 5 | Subagent completion checks |
| `TaskCreated` | A task is created | — | Yes | 5 | Naming and description conventions |
| `TaskCompleted` | A task is marked complete | — | Yes (task stays open) | 5 | Completion criteria (tests, lint) |
| `TeammateIdle` | A teammate is about to go idle | — | Yes | 5 | Keep a teammate working |
| `Notification` | A notification is sent | Notification type (→ `notification-hook.md`) | No | 3 | External forwarding |
| `MessageDisplay` | Assistant text streams to the screen | — | No | 3 | Change displayed text only |
| `InstructionsLoaded` | CLAUDE.md or a rules file is loaded | `session_start`, `nested_traversal`, `path_glob_match`, `include`, `compact` | No | 3 | Compliance tracking |
| `ConfigChange` | A config file changes during the session | `user_settings`, `project_settings`, `local_settings`, `policy_settings`, `skills` | Yes, except `policy_settings` | 3 | Block or audit configuration changes |
| `CwdChanged` | The working directory changes | — | No | 3 | Environment management via `CLAUDE_ENV_FILE` |
| `DirectoryAdded` | A directory is added to the session | `slash_command`, `register_repo_root` | No | 3 | Setup for added roots |
| `FileChanged` | A watched file changes on disk | Literal file names separated by `\|` | No | 3 | Reactive automation (`.envrc`, lockfiles) |
| `WorktreeCreate` | A worktree is being created | — | Yes (any non-zero exit) | 3 | Replace worktree creation; return the path |
| `WorktreeRemove` | A hook-created worktree is being removed | — | Yes (non-zero, if the directory remains) | 3 | Worktree cleanup |
| `PreCompact` | Before compaction | `manual`, `auto` | Yes | 3 | Context preservation (stdout becomes summary instructions) |
| `PostCompact` | After compaction | `manual`, `auto` | No | 3 | State verification |
| `PreModelSwitch` | Before a requested model switch | Model name | Yes | 3 | Model and cost policy |
| `PostModelSwitch` | After the session model changes | Model name | No | 3 | Context for the new model |
| `Elicitation` | An MCP server requests user input | MCP server name | Yes (declines) | 3 | Accept, decline, or cancel the request |
| `ElicitationResult` | After the user answers an elicitation | MCP server name | Yes (declines) | 3 | Change the response before it is sent |

## Selection Rules

- Prefer the narrowest event that matches the workflow gap.
- `FileChanged` uses its matcher as a list of literal file names (`".env|package-lock.json"`), not as a tool name pattern.
- `Stop` and `SubagentStop` are for completion gates, not routine linting after every edit.
- `PreToolUse` with `*` is high-risk and belongs in `Ask First` — it fires on every tool call and adds latency to the entire session.
- `PreToolUse` decisions: `allow` (skips the permission prompt), `deny`, `ask`, and `defer` (`-p` mode only: ends the turn for a later resume). A hook that cannot decide exits 0 with no output; the normal permission flow continues.
- Use MCP Tools for agent actions and Hooks to audit and verify those actions — this separation is the 2026 best practice for deterministic governance.
- Limit hooks per high-frequency event (PreToolUse, PostToolUse) to ≤ 5; target ≤ 200ms per command hook. Keep total synchronous command hooks across all events under 15 — each spawns a separate process, and cumulative startup overhead degrades session responsiveness (real-world reports show 10+ synchronous hooks causing multi-second delays). Consolidate multiple checks into a single dispatcher script where feasible. SessionStart hooks should complete within 1 second.
- Prompt and agent hooks receive the event JSON through `$ARGUMENTS`; without the placeholder it is appended to the prompt. They answer `{"ok": true|false, "reason": "..."}`.
- `PermissionRequest` fires only when a permission dialog is about to show; `PreToolUse` fires before every tool execution regardless of permission status. Use `PreToolUse` for universal enforcement and `PermissionRequest` for permission-specific automation.
- `TaskCreated`/`TaskCompleted` hooks enforce task lifecycle conventions in Agent Teams — use them for naming standards and completion gates (tests, lint) across teammates.
- `Elicitation`/`ElicitationResult` hooks govern MCP server user-input requests — use them to auto-accept trusted servers or block untrusted elicitations.
