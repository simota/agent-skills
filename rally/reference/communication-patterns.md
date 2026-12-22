# Communication Patterns

> Purpose: Read this when sending teammate messages, choosing direct vs team-wide messages, or standardizing teammate reports.

## Table of Contents

1. Message Type Guide
2. Rally -> Teammate Templates
3. Teammate -> Rally Templates
4. Team-Wide Notice Templates
5. Plan Review
6. Peer Messages

## Message Type Guide

| Kind | `SendMessage` form | Use for | Default |
|------|--------------------|---------|---------|
| Direct message | `to` + plain-text `message` | instructions, questions, blocker updates, progress checks | Yes |
| Team-wide notice | one direct message per teammate (`N x` cost) | emergency or team-wide state change only | No |
| Shutdown request | `message: {type: "shutdown_request", reason}` | teammate termination | Once per teammate |
| Shutdown response | `message: {type: "shutdown_response", request_id, approve}` | teammate confirms or rejects shutdown | Only when requested |
| Plan approval | `message: {type: "plan_approval_response", request_id, approve, feedback}` | respond to a teammate's plan approval request | Only when requested |

- The first line of `message` is the recipient's preview: make it a self-contained sentence.
- Do not send other structured JSON status messages. Use natural language.
- When several teammates are affected differently, write separate messages, not one shared text.

## Rally -> Teammate Templates

### Task Start Instruction

```yaml
SendMessage:
  to: "[teammate_name]"
  message: |
    ## Task Start Instruction

    Please begin work on task "[task_name]".

    ### Overview
    [Specific task description]

    ### File Ownership
    - exclusive_write: [pattern list]
    - shared_read: [pattern list]

    ### Completion Criteria
    1. [Criterion 1]
    2. [Criterion 2]

    ### Notes
    - [Any notes]

    When done, mark your task as completed via TaskUpdate.
  summary: "Start instruction for [task_name]"
```

### Blocker Resolved Notification

```yaml
SendMessage:
  to: "[teammate_name]"
  message: |
    Blockers for task "[task_name]" have been resolved.

    Prerequisite task results:
    - [Summary of prerequisite results]
    - Reference files: [file paths]

    Please begin work. Set your task to in_progress via TaskUpdate.
  summary: "Blocker resolved, start work"
```

### Additional Context

```yaml
SendMessage:
  to: "[teammate_name]"
  message: |
    Sharing additional information.

    [Additional context content]

    Please continue work with this information in mind.
  summary: "Additional context provided"
```

### Progress Check

```yaml
SendMessage:
  to: "[teammate_name]"
  message: |
    Please report progress on task "[task_name]".
    Share your current status and remaining estimate.
  summary: "Progress check request"
```

## Teammate -> Rally Templates

### Completion Report

```markdown
## Task Completion Report

**Task:** [task name]
**Status:** Complete

### Changed Files
- [file path 1]: [change description]
- [file path 2]: [change description]

### Test Results
- [test result summary]

### Notes
- [anything noteworthy]
```

### Failure Report

```markdown
## Failure Report

**Task:** [task name]
**Status:** Blocked

### Problem
[Problem details]

### What Was Tried
1. [Attempt 1]
2. [Attempt 2]

### Help Needed
[What is required]
```

### Question

```markdown
## Question

**Task:** [task name]

### Question
[The question]

### Options
A: [Option A]
B: [Option B]

### Recommendation
[If any]
```

## Team-Wide Notice Templates

### Shared File Update

```yaml
SendMessage:
  to: "[each teammate_name in turn]"
  message: |
    [SHARED FILE UPDATE]

    The following shared files have been updated:
    - [file path]: [change description]

    Please reference the latest version and continue your work.
    Report to Rally if this impacts your work.
  summary: "Shared file update notification"
```

### Emergency Stop

```yaml
SendMessage:
  to: "[each teammate_name in turn]"
  message: |
    [EMERGENCY STOP]

    Due to [reason], please temporarily halt all work.
    Save your current work state and stand by until further notice.
  summary: "Emergency stop instruction"
```

## Plan Review

Claude Code auto-approves the plan of a teammate that was spawned while the lead was in plan mode. To make Rally the reviewer, tell the teammate in its prompt to send the plan and wait for a reply before editing. Reply with approval, or with numbered fix points and a request to resubmit.

If a `plan_approval_request` arrives, echo its `request_id`:

```yaml
SendMessage:
  to: "[teammate_name]"
  message:
    type: "plan_approval_response"
    request_id: "[request ID]"
    approve: false
    feedback: "1. [Fix point 1] 2. [Fix point 2]"
```

## Peer Messages (teammate-to-teammate)

Teammates should not initiate peer messages unless explicitly instructed. If they are enabled for a specific workflow:

- Instruct teammates to copy Rally on important decisions.
- Monitor for coordination drift during `MONITOR`.

Cross-agent handoff headers such as `## SHERPA_TO_RALLY_HANDOFF` and `## RALLY_TO_NEXUS_HANDOFF` live in `reference/integration-patterns.md`.
