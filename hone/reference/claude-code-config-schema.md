# Claude Code Config Audit Map

**Purpose:** Where Claude Code configuration lives, which keys each audit code reads, and the syntax traps that make a rule silently ineffective.
**Read when:** Auditing `~/.claude/` or proposing configuration changes.

Key names, defaults, and allowed values change with the CLI. Read them during FETCH, and never quote a default from memory:

| Need | T1 source |
|------|-----------|
| Every settings key, scope, default | `code.claude.com/docs/en/settings-reference` |
| Files and precedence | `code.claude.com/docs/en/settings` |
| Environment variables | `code.claude.com/docs/en/env-vars` |
| Permission rule syntax | `code.claude.com/docs/en/permissions` |
| MCP scopes and variable expansion | `code.claude.com/docs/en/mcp` |
| Hook events and output schemas | `code.claude.com/docs/en/hooks` |

---

## Config File Locations

| File | Scope |
|------|-------|
| `managed-settings.json` in the OS system directory (macOS: `/Library/Application Support/ClaudeCode/`), MDM, or server-managed | Managed; highest precedence |
| `<project>/.claude/settings.local.json` | Project local; gitignored, personal |
| `<project>/.claude/settings.json` | Project shared; committed |
| `~/.claude/settings.json` | User; every project |
| `~/.claude.json` | Claude Code's own state, including user- and local-scope MCP servers; inspect only its `mcpServers` entries |
| `<project>/.mcp.json` | Project-scope MCP servers |
| `~/.claude/CLAUDE.md`, `<project>/CLAUDE.md`, `<project>/.claude/CLAUDE.md` | Instructions |
| `.claude/commands/`, `.claude/skills/` | Commands and skills |

Precedence: managed > `--settings` > project local > project shared > user. List keys such as `permissions.allow` merge across scopes. Confirm the active sources with `/status` and rejected entries with `claude doctor`.

Validate edits with `"$schema": "https://json.schemastore.org/claude-code-settings.json"`; the schema can lag the newest CLI release.

---

## Permissions

| Pattern | Meaning | Safety |
|---------|---------|--------|
| `"Bash(npm run test *)"` | Commands matching the glob | Scope narrowly |
| `"Bash"` | All bash commands | High risk — avoid globally |
| `"WebFetch(domain:example.com)"` | Fetch from one domain | — |
| `"mcp__<server>__*"` / `"mcp__<server>__<tool>"` | All tools of a server / one tool | Name the server |
| `"Agent(<name>)"` | One subagent | Use in deny |
| `"Read(./.env)"`, `"Read(./**/*credentials*)"` | File reads | Use in deny for secrets |

Traps:

- An allow glob without a literal server prefix (`"*"`, `"mcp__*"`) is skipped and approves nothing; the same glob in `deny` or `ask` does match.
- An `mcp__` rule with parentheses is skipped.
- `Bash(curl *)` does not match `/usr/bin/curl` or `sh -c 'curl …'`; pair it with the sandbox network allowlist.
- `permissions.defaultMode` values `auto` and `bypassPermissions` take effect only from user or managed settings.

### Recommended Deny Rules

```json
"deny": [
  "Bash(curl *)",
  "Bash(wget *)",
  "Read(./.env)",
  "Read(./.env.*)",
  "Read(./secrets/**)",
  "Read(./**/*credentials*)",
  "Read(./**/*secret*)"
]
```

### Permission Audit Criteria

- **CCP1**: Broad `Bash` allow in global settings is risky
- **CCP2**: Missing deny rules for destructive operations
- **CCP3**: Same pattern in both allow and deny (deny wins, but redundant)
- **CCP4**: References to tools/servers that no longer exist

Enterprise hardening: `permissions.disableBypassPermissionsMode: "disable"`.

---

## Keys Read by Each Audit Code

| Code | Keys |
|------|------|
| CCM1-2 | `model`, `ANTHROPIC_MODEL` |
| CCE1-5 | `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`, `ENABLE_TOOL_SEARCH`, `CLAUDE_CODE_MAX_OUTPUT_TOKENS`, `MAX_THINKING_TOKENS`, telemetry variables (`CLAUDE_CODE_ENABLE_TELEMETRY`, `DISABLE_TELEMETRY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`) |
| CCD1-5 | `outputStyle`, `attribution` (replaces the deprecated `includeCoAuthoredBy`), `cleanupPeriodDays`, `autoUpdatesChannel` (prefer `"stable"` for production), `respectGitignore` |
| CCB1-2 | `sandbox.enabled`, `sandbox.filesystem.denyRead`, `sandbox.network.allowedDomains`, `sandbox.excludedCommands` |
| CCH1-8 | `hooks`, `disableAllHooks`, `allowManagedHooksOnly`, `allowedHttpHookUrls`, `httpHookAllowedEnvVars` |
| CCS1-11 | `mcpServers` in `~/.claude.json` and `.mcp.json`; `enableAllProjectMcpServers`, `enabledMcpjsonServers`, `disabledMcpjsonServers`, `allowedMcpServers`, `deniedMcpServers` |
| CCPL1-4 | `enabledPlugins`, `extraKnownMarketplaces`, `strictKnownMarketplaces`, `blockedMarketplaces` |

Flag `verbose: true` left on permanently (M3 equivalent).

---

## Hooks

This section is the audit scope only. Hook design, configuration, and debugging use Hone's explicit `hook*` recipes and `reference/hooks/`.

- **Validity**: Hook commands are executable and paths exist
- **Security**: No plaintext secrets in hook commands or environment
- **Matcher validity**: Tool matchers reference existing tools
- **Recipe switch**: Complex hook logic should be reviewed through the matching Hone `hook*` recipe

---

## MCP Servers

```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "@scope/mcp-server"],
      "env": { "API_KEY": "${API_KEY}" }
    }
  }
}
```

- **CCS1**: Server command exists and is executable
- **CCS2**: No unused/orphaned server configs
- **CCS3**: No plaintext secrets — use `${VAR}` or `${VAR:-default}` expansion
- **CCS4**: Server packages are current
- **CCS5**: Global vs project placement is appropriate

---

## CLAUDE.md, Commands, Auth

- **CCI1**: At least one instruction file exists (global recommended)
- **CCI2**: Content reflects current project state and tool capabilities
- **CCI3**: No API keys, tokens, or credentials in instruction files
- **CCI4**: Project and global instructions are consistent; check `<project>/.claude/CLAUDE.md` for duplicates of the root file
- **CCK1**: Command files are valid Markdown
- **CCK2**: No hardcoded secrets in command templates
- **CCA1**: Authentication method is set up and working
- **CCA2**: `ANTHROPIC_API_KEY` not hardcoded in settings.json or CLAUDE.md

> **NEVER read:** `~/.claude/credentials.json`, `~/.claude/statsig/`, or any auth/session files.

---

## Model Configuration

`--model` overrides `ANTHROPIC_MODEL`, which overrides the `model` settings key. `/model` switches a running session and saves the choice as the default.

### Current Model Identifiers

| Model | ID | Recommendation |
|-------|-----|----------------|
| Claude Fable 5.2 | `claude-fable-5-2` | Highest capability; frontier reasoning, long-running agents. Thinking always on; effort defaults to `high` |
| Claude Opus 5.6 | `claude-opus-5-6` | Complex agentic coding and enterprise work; 1M context. Thinking always on; API effort defaults to **`medium`** — start there and raise it only for a measured gain |
| Claude Sonnet 5.6 | `claude-sonnet-5-6` | Balanced performance and speed. Thinking always on; effort defaults to `medium` |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Fast; simple tasks. Effort defaults to `medium` |

Previous generations still served: `claude-fable-5-1`, `claude-fable-5`, `claude-opus-5-5`, `claude-opus-5`, `claude-sonnet-5-5`, `claude-sonnet-5`, `claude-haiku-4-5` (model list as of 2026-12; verify with `GET /v1/models`).

> `ultracode` in the Claude Code effort menu is not an API effort level — it pairs `xhigh` with standing permission to launch multi-agent workflows.
