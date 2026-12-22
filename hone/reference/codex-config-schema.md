# Codex Config Audit Map

**Purpose:** Which `~/.codex/config.toml` settings Hone audits, the recommended posture for each, and the retired keys to flag.
**Read when:** Auditing `~/.codex/config.toml` or proposing configuration changes.

Key names, defaults, and feature flags change with every release. Read the full key list during FETCH from the T1 configuration reference (`learn.chatgpt.com/docs/config-file/config-reference`, reached from `developers.openai.com/codex/config-reference`).

---

## Core Settings

| Key | Allowed values | Recommendation |
|-----|----------------|----------------|
| `model` | Supported authorized model ID | Verify current stable availability in `_common/CLI_COMPATIBILITY.md`; inherit explicit user selection |
| `model_provider` | Provider ID (default `openai`) | Match to model availability |
| `model_reasoning_effort` | Model/runtime dependent | Verify current official schema and effective settings; no automatic maximum or spend escalation |
| `model_reasoning_summary` | `auto`, `concise`, `detailed`, `none` | `concise` for transparency without verbosity |
| `model_verbosity` | `low`, `medium`, `high` | `medium` for balanced output |
| `hide_agent_reasoning` | boolean | Keep `false` for transparency |
| `show_raw_agent_reasoning` | boolean | Do not enable by default or request private reasoning reproduction; use observable decisions and tool evidence |
| `approval_policy` | `on-request`, `never`, `{ granular = { ... } }` | `on-request` for safety |
| `sandbox_mode` | `read-only`, `workspace-write`, `danger-full-access` | `workspace-write` for balanced security; flag `danger-full-access` as P0 |
| `history.persistence` | `save-all`, `none` | Match the user's retention needs |

## Retired Values to Flag

| Found in config | Action |
|-----------------|--------|
| `wire_api = "chat"` | P0: hard error. `responses` is the only supported value |
| `approval_policy = "untrusted"` | Unsupported; replace with `on-request` |
| `approval_policy = "on-failure"` | Deprecated; replace with `on-request` |
| `provider = ...` | Not a config key; use `model_provider` |
| `personality = "friendly"` / `"pragmatic"` | Deprecated and without effect; remove |
| `[features] personality`, `web_search*` | Removed or deprecated toggles; remove |
| `profile` / `[profiles.*]` in project-local config | Ignored; use a profile file `$CODEX_HOME/<name>.config.toml` selected with `--profile <name>` |
| `~/.codex/config.json` | Legacy pre-TOML config; delete if present |

## Trust Levels

```toml
[projects."/path/to/project"]
trust_level = "trusted"
```

| Level | Use when |
|-------|----------|
| `"trusted"` | Personal projects, well-tested repos |
| `"untrusted"` | Third-party code, sensitive repos; project-scoped `.codex/` layers are skipped |

### Trust Level Audit Criteria

- **Stale paths**: Projects that no longer exist on disk
- **Over-trust**: Sensitive dirs (home, `.ssh/`, `.aws/`) marked as trusted
- **Under-trust**: Personal projects unnecessarily restricted
- **Wildcard paths**: Overly broad trust patterns
- **External volumes**: Removable/network paths that may not be mounted

## Feature Flags

Compare `[features]` with the flag list and status column in the T1 reference. Recommend enabling only flags marked stable; report experimental and under-development flags as `ask-first`.

## MCP Server Configuration

```toml
[mcp_servers.server-name]
command = "/absolute/path/to/binary"
args = ["arg1", "arg2"]
env = { KEY = "value" }
```

### MCP Audit Criteria

- **Accessibility**: Server binary exists and is executable
- **Path**: Use absolute paths to avoid PATH resolution issues
- **Version**: Server is up-to-date
- **Necessity**: Server is actively used
- **Security**: No secrets in plaintext args/env

## Rules

```
# ~/.codex/rules/default.rules
prefix_rule(pattern=["git", "add"], decision="allow")
```

### Rules Audit Criteria

- **Overly specific**: Individual command rules that should be generalized
- **Redundant**: Rules subsumed by broader patterns
- **Missing**: Common commands that lack allow rules

## Other Configuration Files

| File | Audit focus |
|------|-------------|
| `~/.codex/instructions.md` | Non-empty, clear, up-to-date |
| `~/.codex/AGENTS.md` | Priority clarity, no redundancy |
| `~/.codex/rules/` | No duplicates, valid patterns |

## Display and Notice

- Status-line items: list the available IDs with `/statusline`; `null` or `[]` hides the line.
- `[notice]` is managed by the CLI. Stale migration prompts are safe to remove manually.
