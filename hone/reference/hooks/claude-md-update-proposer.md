# Stop Hook — CLAUDE.md Update Proposer Recipe

Pattern for a **Stop hook** that runs when Claude finishes responding, compares the session's accumulated learnings against the project's `CLAUDE.md`, and surfaces a structured update proposal. The hook is **non-blocking** by design — it never auto-edits `CLAUDE.md`, only proposes.

[Source: claude.com — *How Claude Code works in large codebases* (2026)](https://claude.com/blog/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)

---

## 1. Why a Stop Hook (not a slash command)

A slash command is opt-in; it only runs when the user remembers. The Stop event fires each time the main agent finishes a response, which is when the freshest information about "what we just learned" is still in context. The agent has just produced output, debugged something, or made a decision — that is the only moment when the gap between `CLAUDE.md` and reality is most visible.

A blocking variant (`exit 2`) would be hostile — sessions must always be terminable. Use a **non-blocking advisory** that writes a proposal file, tells the user with `systemMessage`, and exits 0.

## 2. Event Selection

| Choice | Rationale |
|--------|-----------|
| Event: `Stop` | Fires after every response, not once per session. The script keeps one proposal file per session and announces it once. |
| Matcher: omit | `Stop` ignores matchers. |
| Type: `command` | Fast and free of token cost. See §4 for why `prompt` does not fit. |
| `timeout: 10` | Seconds. The hook must not hold up the turn. |
| Not `async` | The `systemMessage` of an async hook is not shown to the user. |
| `exit 0` always | This is advisory, not enforcement. Never `exit 2`. |

## 3. Command Hook Sketch

```bash
#!/usr/bin/env bash
# Stop hook: propose CLAUDE.md updates from the just-finished session.
# Non-blocking; writes a proposal file and exits 0.

set -uo pipefail

CLAUDE_MD="${CLAUDE_PROJECT_DIR:-.}/CLAUDE.md"
PROPOSAL_DIR="${CLAUDE_PROJECT_DIR:-.}/.claude/proposals"
mkdir -p "$PROPOSAL_DIR"

# Read Stop event JSON from stdin
input=$(cat)
session_id=$(printf '%s' "$input" | jq -r '.session_id // "unknown"')
transcript=$(printf '%s' "$input" | jq -r '.transcript_path // ""')

# Skip if no transcript (early-exit cases, e.g. ctrl-C)
[ -z "$transcript" ] && exit 0

# Lightweight heuristic: detect candidate "rules we should have known"
# - Repeated apologies ("I should have")
# - Repeated tool failures of the same shape
# - New file types or build commands encountered for the first time
candidates=$(grep -E '(should have|forgot to|now I see that|the convention here is)' "$transcript" 2>/dev/null | head -20)

[ -z "$candidates" ] && exit 0

out="$PROPOSAL_DIR/claude-md-proposal-$session_id.md"
first=1; [ -f "$out" ] && first=0

{
  echo "# CLAUDE.md update proposal — session $session_id"
  echo
  echo "## Candidates extracted from this session"
  echo
  printf '%s\n' "$candidates" | sed 's/^/- /'
  echo
  echo "## Recommended action"
  echo "- Review each candidate."
  echo "- Add to \`$CLAUDE_MD\` only those that are project-durable (not session-specific)."
  echo "- For rule-shaped items that can run automatically, consider a hook instead of a CLAUDE.md line."
} > "$out"

# Announce the file once per session
[ "$first" = 1 ] && jq -n --arg m "[CLAUDE.md proposer] Drafted update proposal: $out" '{systemMessage:$m}'
exit 0
```

## 4. Why Not a Prompt Hook

A `prompt` hook answers only `{"ok", "reason"}`, cannot read the transcript or write a file, and does not support `async`. On `Stop`, `ok: false` makes Claude continue. When the candidates need synthesis, ask Claude to review the proposal file in a later turn.

## 5. Filtering Rules (what NOT to propose)

The proposer must filter aggressively. Most session-level observations are not durable rules:

| Reject if | Why |
|-----------|-----|
| The rule restates a linter / formatter / type-checker rule | Anti-bloat — tooling already enforces it. |
| The rule mentions a specific file path or function name | Likely tactical, not project-wide. |
| The rule's "why" is "I made this mistake once" | Anecdote, not pattern. Wait for 3+ recurrences. |
| The rule duplicates content already in CLAUDE.md / AGENTS.md | Duplicate. |
| The rule expresses a preference rather than a constraint | Style drift, not project rule. |
| The rule is reversible by a hook | Author the hook instead (Hone). |

## 6. Pairing with Hone

Hone audits the *quality* of an existing CLAUDE.md (line count, density, instruction budget). This proposer feeds *new candidate content* into that audit cycle. Recommended chain when proposals accumulate:

`Stop hook produces proposal → user reviews → if 3+ accepted, route to Hone for re-audit of CLAUDE.md density and progressive-disclosure split.`

## 7. Anti-Patterns

- ❌ Auto-edit `CLAUDE.md` from the hook — gives Claude write authority over its own instructions, a self-modification footgun.
- ❌ `exit 2` — it makes Claude continue instead of stopping.
- ❌ Print the proposal text on stdout next to the JSON — the JSON is then ignored. Write the text to the proposal file.
- ❌ A new file per response — accumulates noise; keep one file per session.

## 8. When This Recipe Is the Wrong Tool

- The team already runs a formal retrospective process — duplicate channel.
- The project has no `CLAUDE.md` yet — start there first (route to `Sigil` or `Hone`).
- The session is non-interactive / CI / `-p` flag — Stop hooks still fire, but the proposal has no human reviewer; output to a long-lived log or skip.

---

Pair this recipe with the SessionStart recipe (`reference/hooks/sessionstart-hook.md`) for a full open/close lifecycle: SessionStart loads context, Stop proposes durable updates from what was learned.
