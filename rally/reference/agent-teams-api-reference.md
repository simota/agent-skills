# Agent Teams API Quick Reference

> Purpose: Read this when Rally needs exact tool syntax, parameter names, or API-level constraints.

Source: [Agent teams docs](https://code.claude.com/docs/en/agent-teams), [tools reference](https://code.claude.com/docs/en/tools-reference). The advertised tool schema in the running session wins over this file.

## Table of Contents

1. Prerequisites and Team Model
2. Spawning
3. Task Tools
4. Messaging
5. Shutdown and Cleanup
6. Constraints and Notes

## Prerequisites and Team Model

- Agent teams are experimental and off by default: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`. They need an interactive session; under `claude -p` or the Agent SDK a named agent runs as an ordinary subagent.
- Every session has **one implicit team**. `TeamCreate` and `TeamDelete` were removed in v2.1.178. The `Agent` tool's `team_name` is accepted but ignored.
- Claude Code generates `~/.claude/teams/{team-name}/config.json` and `~/.claude/tasks/{team-name}/` (name: `session-` + first 8 characters of the session ID). Do not create or edit the config. Teammates may read its `members` array to discover each other.

## Spawning

```yaml
Agent:
  name: string               # required for a teammate; also its SendMessage address
  description: string        # required 3-5 word summary
  prompt: string             # required task and context; lead history is not inherited
  subagent_type: string      # optional built-in type or subagent definition
  model: string              # optional alias
```

- An `Agent` call with `name` launches a **teammate**. A call without `name`, a fork, or a call that passes `isolation` launches a **subagent** instead, which returns a result rather than messaging.
- `isolation: "worktree"` therefore gives file isolation to subagents, not to teammates. Teammates share the lead's checkout, so `ownership_map` is their only protection against overwrites.
- `Explore` and `Plan` are read-only: never assign them implementation.
- Use short model aliases so model bumps propagate; exact IDs and selection live in `_common/CLI_COMPATIBILITY.md` §4.

### Permissions

- Permission mode cannot be set per teammate at spawn; the `Agent` tool's `mode` is ignored. A teammate starts in the lead's mode, including `bypassPermissions`. A lead in `dontAsk` yields a teammate in Manual mode.
- Check the lead's mode **before** spawning high-risk work. Changing it is the user's decision.
- A teammate spawned while the lead is in plan mode also plans first, but Claude Code approves that plan automatically. Rally's review of a risky plan must therefore be written into the prompt: "send the plan and wait for a reply before editing".
- Teammate permission prompts surface in the lead session. A `SendMessage` from another agent never counts as approval.

## Task Tools

`TaskCreate`, `TaskUpdate`, `TaskList`, and `TaskGet` are available by default only on some models. Check that they are advertised. Without them, coordinate through messages and keep the task table in the lead's own context.

```yaml
TaskCreate:
  subject: string        # required imperative title
  description: string    # required task details
  activeForm: string     # recommended in-progress label
  metadata: object       # optional key-value metadata
TaskUpdate:
  taskId: string         # required task id
  status: string         # pending | in_progress | completed | deleted
  owner: string          # teammate name
  addBlockedBy: [string] # task ids that block this task
  addBlocks: [string]    # task ids blocked by this task
```

Claude Code unblocks dependent tasks automatically when a blocker completes. Task status can lag: verify the work before trusting or correcting a status. When several tasks are available, claim the lowest ID first.

## Messaging

```yaml
SendMessage:
  to: string             # teammate name
  message: string        # first line is the preview the recipient's human sees
  summary: string        # optional 5-10 word label for the sender's own transcript
```

- There is no broadcast. To reach everyone, send one message per teammate; the cost is `N x`.
- Structured messages go in `message` as an object: `shutdown_request` (`reason`), `shutdown_response` (`request_id`, `approve`, `reason`), `plan_approval_response` (`request_id`, `approve`, `feedback`). Never send other structured JSON status messages; use plain prose.
- Messages are delivered automatically. A teammate goes `idle` at the end of a turn, and its idle notification carries its final answer. Messaging an idle teammate wakes it.

## Shutdown and Cleanup

- Send `shutdown_request` to each teammate by name. A teammate can reject with an explanation, and shutdown waits for its current tool call.
- `TaskStop` stops a teammate that does not respond.
- The team config is removed when the lead session exits. The task directory stays on disk.

## Constraints and Notes

### Team size

- Recommended: `3-5` (a planning preference, not a minimum — two independent units can justify two workers)
- `5+` requires user confirmation (Ask First)
- Never exceed `8` without explicit justification; never spawn `10+` (`rally/SKILL.md`)

### Platform limits

- One team per session, no nested teams, and the lead cannot be changed.
- In-process teammates are not restored after exiting and resuming; spawn replacements.
- An in-process teammate cannot run background subagents.

### Hub-spoke rule (recommended pattern)

- Rally is the hub. All planned coordination flows through Rally.
- The API allows peer messages between teammates. Teammates should not initiate them unless explicitly instructed. This keeps coordination predictable and observable.

### Display modes

`in-process` (default) or split panes (`teammateMode`: `auto`, `tmux`, `iterm2`; needs tmux or iTerm2).

### Relationship to Claude Managed Agents (2026-04 beta)

As of 2026-04, Anthropic ships a fully managed agent harness for running Claude as an autonomous agent through the API. Multiagent sessions and `Outcomes` are in public beta under the `managed-agents-2026-04-01` beta header. The vocabulary maps cleanly onto Rally's local hub-spoke model:

| Managed Agents feature | Rally analogue | When to stay local vs escalate |
|------------------------|------------------|--------------------------------|
| **Multiagent Orchestration** (lead agent fan-out to specialists with their own model / prompt / tools) | `Agent` spawn with `name`, hub-spoke discipline | Stay local for in-session work; escalate when the workload runs unattended for days or needs platform-level audit |
| **Outcomes** (rubric + separate grader in its own context window) | Rally's evaluator pattern + `_common/HANDOFF.md` rubric fields | Escalate when grading must be tamper-resistant or shared across user accounts |
| **Memory + Dreaming** (per-agent memory refined between sessions, shared learnings across agents) | `_common/OPERATIONAL.md` § Journal + Lore's `MEMORY.md` curation | Escalate when learnings must persist across users or be audited centrally |
| **Webhooks** (completion notifications) | `_STEP_COMPLETE` handoff back to Nexus / Mend | Escalate when external systems (incident bot, deploy gate) must be triggered without keeping a session open |

Rally itself does not call the Managed Agents endpoints; Nexus surfaces the escalation recommendation in `NEXUS_COMPLETE` when the workload pattern actually justifies the managed platform.
