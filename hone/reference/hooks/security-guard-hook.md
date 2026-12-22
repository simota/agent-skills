# Security Guard Hook

Reference for Hone's `hook` recipe (security signal). PreToolUse hooks for blocking dangerous operations, secret detection, sensitive file protection, and MCP tool ACL.

> Defense-in-depth alongside `_common/BOUNDARIES.md`. Hooks enforce at runtime; agent boundaries inform intent.

---

## 1. PreToolUse Decision Model

PreToolUse hook stdin:
```json
{
  "hook_event_name": "PreToolUse",
  "tool_name": "Bash" | "Write" | "Edit" | "mcp__*",
  "tool_input": { ... },
  "session_id": "uuid",
  "cwd": "/path"
}
```

Output (exit 0, stdout holds this one JSON object and nothing else):
```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "human-readable rationale"
  }
}
```

| Result | Effect |
|---|---|
| `deny` | Blocks the call; the reason goes to Claude |
| `ask` | Shows the permission prompt |
| `allow` | **Skips the user's permission prompt** (deny and ask rules still apply) |
| `defer` | `-p` mode only: ends the turn so that the caller can resume it |
| exit 0, no output | No decision; the normal permission flow continues |
| exit 2 | Blocks; stderr is the reason |

**A guard never returns `allow` for "no match".** It exits 0 with no output. An `allow` there auto-approves every command that the patterns missed. A top-level `permissionDecision` is ignored, so the guard has no effect.

`updatedInput` (inside `hookSpecificOutput`) replaces the whole input object: include the unchanged fields.

Each script below starts with this helper:
```bash
decide() {  # decide <deny|ask> <reason>
  jq -n --arg d "$1" --arg r "$2" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
}
```

---

## 2. Dangerous Bash Patterns

```bash
#!/bin/bash
# ~/.claude/scripts/security-bash-guard.sh
decide() {
  jq -n --arg d "$1" --arg r "$2" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
}
INPUT=$(cat)
TOOL=$(echo "$INPUT" | jq -r .tool_name)

[ "$TOOL" != "Bash" ] && exit 0

CMD=$(echo "$INPUT" | jq -r .tool_input.command)

# Patterns to deny
DENY_PATTERNS=(
  'rm -rf /'
  'rm -rf ~'
  'rm -rf \*'
  'chmod -R 777'
  'mkfs\.'
  'dd if=.+of=/dev/'
  ':\(\)\{ :\|:& \};:'  # fork bomb
  'curl .+ \| (sudo )?bash'
  'wget .+ \| (sudo )?bash'
  '> /dev/sda'
)

for PATTERN in "${DENY_PATTERNS[@]}"; do
  if echo "$CMD" | grep -qE -- "$PATTERN"; then
    decide deny "Blocked: matches $PATTERN"
    exit 0
  fi
done

# git push --force to main/master
if echo "$CMD" | grep -qE 'git push.+--force.+(main|master)\b' || \
   echo "$CMD" | grep -qE 'git push.+--force\b.*\b(main|master)\s*$'; then
  decide deny "Blocked: force-push to main/master"
  exit 0
fi

exit 0
```

---

## 3. Sensitive File Protection (Write/Edit)

```bash
#!/bin/bash
# ~/.claude/scripts/security-file-guard.sh
decide() {
  jq -n --arg d "$1" --arg r "$2" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
}
INPUT=$(cat)
TOOL=$(echo "$INPUT" | jq -r .tool_name)

case "$TOOL" in
  Write|Edit) ;;
  *) exit 0 ;;
esac

PATH_VAL=$(echo "$INPUT" | jq -r .tool_input.file_path)

# Sensitive file patterns
SENSITIVE_PATTERNS=(
  '\.env$'
  '\.env\.'
  '/id_rsa$'
  '/id_ed25519$'
  '\.pem$'
  '\.p12$'
  '\.key$'
  '/secrets\.json$'
  '/credentials(\.json)?$'
  '/\.npmrc$'   # may contain auth tokens
  '/\.aws/credentials$'
  '/\.gcloud/credentials\.db$'
)

for PATTERN in "${SENSITIVE_PATTERNS[@]}"; do
  if echo "$PATH_VAL" | grep -qE -- "$PATTERN"; then
    decide ask "Sensitive file: $PATH_VAL requires confirmation"
    exit 0
  fi
done

exit 0
```

For higher security: use `"deny"` instead of `"ask"`.

---

## 4. Secret Regex in Tool Input

Detect secrets being written/passed:
```bash
#!/bin/bash
# ~/.claude/scripts/security-secret-guard.sh
decide() {
  jq -n --arg d "$1" --arg r "$2" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
}
INPUT=$(cat)
TOOL=$(echo "$INPUT" | jq -r .tool_name)

case "$TOOL" in
  Write|Edit) CONTENT=$(echo "$INPUT" | jq -r '.tool_input.content // .tool_input.new_string') ;;
  Bash) CONTENT=$(echo "$INPUT" | jq -r .tool_input.command) ;;
  *) exit 0 ;;
esac

# Common secret patterns
SECRET_PATTERNS=(
  'AKIA[0-9A-Z]{16}'                               # AWS access key
  'aws_secret_access_key.*[A-Za-z0-9/+=]{40}'      # AWS secret
  'sk-[A-Za-z0-9]{40,}'                            # OpenAI / Stripe / generic
  'sk-ant-api[0-9]{2}-[A-Za-z0-9_-]{90,}'          # Anthropic API key
  'ghp_[A-Za-z0-9]{36}'                            # GitHub PAT
  'github_pat_[A-Za-z0-9_]{82}'                    # GitHub fine-grained PAT
  'xox[baprs]-[A-Za-z0-9-]{10,}'                   # Slack token
  'eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}'  # JWT
  '-----BEGIN [A-Z ]+PRIVATE KEY-----'             # PEM private key
)

for PATTERN in "${SECRET_PATTERNS[@]}"; do
  if echo "$CONTENT" | grep -qE -- "$PATTERN"; then
    decide deny "Secret detected: $(echo "$PATTERN" | head -c 30)..."
    exit 0
  fi
done

exit 0
```

### Redact instead of deny (Write)
```bash
echo "$INPUT" | jq '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",
  permissionDecisionReason:"Secret redacted; confirm the modified content",
  updatedInput:(.tool_input | .content |= gsub("sk-[A-Za-z0-9]{40,}";"[REDACTED]"))}}'
```

---

## 5. MCP Tool ACL

```bash
#!/bin/bash
# ~/.claude/scripts/security-mcp-guard.sh
decide() {
  jq -n --arg d "$1" --arg r "$2" \
    '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:$d,permissionDecisionReason:$r}}'
}
INPUT=$(cat)
TOOL=$(echo "$INPUT" | jq -r .tool_name)

# Only filter MCP tools
[[ "$TOOL" != mcp__* ]] && exit 0

# Read denylist from env (comma-separated)
DENYLIST="${HONE_BLOCKED_MCP_TOOLS:-}"

IFS=',' read -ra DENIED <<< "$DENYLIST"
for D in "${DENIED[@]}"; do
  if [ "$TOOL" = "$D" ] || [[ "$TOOL" == "$D"* ]]; then
    decide deny "MCP tool $TOOL is on denylist"
    exit 0
  fi
done

exit 0
```

Usage:
```bash
export HONE_BLOCKED_MCP_TOOLS="mcp__shell__exec,mcp__notion__delete_page"
```

---

## 6. CI Auto-Deny Escalation

In CI environments, "ask" cannot be answered. Escalate all asks to deny:
```bash
escalate_in_ci() {  # stdin: guard output
  if [ "${CI:-}" = "true" ] || [ -n "${GITHUB_ACTIONS:-}" ]; then
    jq '.hookSpecificOutput |= (if .permissionDecision == "ask"
      then .permissionDecision = "deny" | .permissionDecisionReason = "Auto-denied (ask in CI): " + .permissionDecisionReason
      else . end)'
  else cat; fi
}
```

---

## 7. Compositions

Single hook composing all guards:
```bash
#!/bin/bash
# ~/.claude/scripts/security-all.sh
INPUT=$(cat)

# A deny from any guard wins over an ask from an earlier one
ASK=""
for GUARD in bash file secret mcp; do
  RESULT=$(echo "$INPUT" | ~/.claude/scripts/security-${GUARD}-guard.sh) || {
    echo "security-${GUARD}-guard failed" >&2; exit 2; }
  [ -z "$RESULT" ] && continue
  case "$(echo "$RESULT" | jq -r .hookSpecificOutput.permissionDecision)" in
    deny) echo "$RESULT"; exit 0 ;;
    ask) [ -z "$ASK" ] && ASK="$RESULT" ;;
  esac
done

[ -n "$ASK" ] && echo "$ASK"
exit 0
```

Settings.json:
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "",
        "hooks": [
          { "type": "command", "command": "~/.claude/scripts/security-all.sh", "timeout": 10, "onFailure": "block" }
        ]
      }
    ]
  }
}
```

`timeout` is in seconds. `onFailure: "block"` (v2.1.295+) blocks the call when the hook cannot start, crashes, or times out; without it those failures let the call proceed.

---

## 8. Audit Logging (PostToolUse, complementary)

Log all tool uses for security audit:
```bash
#!/bin/bash
# ~/.claude/scripts/security-audit-log.sh
INPUT=$(cat)
LOG=~/.claude/audit/$(date +%Y-%m).jsonl
mkdir -p "$(dirname "$LOG")"
echo "$INPUT" | jq -c '. + {logged_at: now}' >> "$LOG"
exit 0
```

```json
{
  "PostToolUse": [
    {
      "matcher": "",
      "hooks": [{ "type": "command", "command": "~/.claude/scripts/security-audit-log.sh", "async": true }]
    }
  ]
}
```

---

## 9. Common Pitfalls

| Pitfall | Avoidance |
|---|---|
| Regex too broad → blocks legitimate ops | Test against false-positive corpus |
| Regex too narrow → misses variants | Test with obfuscated examples |
| Hook crashes or times out → tool proceeds | `onFailure: "block"`; avoid `set -e` |
| `allow` on "no match" → permission prompts disappear | Exit 0 with no output |
| Pattern matching treated as a security boundary | Back it with permission `deny` rules and the sandbox |
| Slow regex → tool feels laggy | Keep <100ms per check |
| Secret patterns hardcoded → outdated | Update list periodically; consider gitleaks rule sync |
| jq missing → hook fails | Document install requirement |
| Asking for confirmation in CI → nobody can answer | Detect `$CI`; auto-deny |
| Allowing `git push --force` to PR branches | Allowlist non-main branches |
| Blocking own .env edit when bootstrapping | Provide `BYPASS=1` env var with explicit user opt-in |
| Logging secrets to audit log | Redact secrets before logging |

---

## 10. Decision Walkthrough Template

```
Threat surface:
  □ Dangerous Bash (rm -rf /, fork bomb, curl|bash)
  □ Sensitive file write (.env, .pem, secrets)
  □ Secret leakage in input (API keys, JWTs, PEM)
  □ MCP tool ACL (denylist via env)

Decision behavior per match:
  □ deny (block + log)
  □ ask (interactive confirm)
  □ ask + redact (updatedInput)
  □ no match → exit 0, no output

CI behavior:
  □ Escalate ask → deny
  □ Allow opt-out via BYPASS=1 env

Performance budget: <100ms per hook

Audit:
  □ PostToolUse audit log (JSONL with redaction)
  □ Log path: ~/.claude/audit/YYYY-MM.jsonl

Setup:
  □ chmod +x scripts
  □ Test with malicious input examples
  □ Document BYPASS env var usage
  □ Check registration with /hooks
```

---

## 11. References
- [Claude Code hooks reference](https://code.claude.com/docs/en/hooks)
- gitleaks (secret pattern reference)
- OWASP Cheat Sheet: Logging
- AWS / GitHub / OpenAI / Slack secret format docs
- Knight Capital 2012 incident (flag reuse) — referenced by Sweep / Hone
