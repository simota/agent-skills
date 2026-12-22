# Web Sources

**Purpose:** Information source tier classification, search query templates, and freshness management for Codex CLI, Antigravity CLI, and Claude Code best practices.
**Read when:** Entering the FETCH phase or when web research is required.

---

## Source Tier Classification

| Tier | Description | Trust | Examples | Usage |
|------|-------------|-------|---------|-------|
| **T1** | Official documentation | Highest | Codex CLI docs, OpenAI platform docs, Antigravity CLI docs, Google AI docs, Claude Code docs, Anthropic docs | Accept directly; cite as authoritative |
| **T2** | Official repo & maintainer | High | openai/codex GitHub, google-gemini/gemini-cli GitHub, anthropics/claude-code GitHub, OpenAI blog, Google AI blog, Anthropic blog, maintainer statements | Accept with verification; cross-reference with T1 |
| **T3** | Community knowledge | Medium | Reddit, developer blogs, X/Twitter, YouTube tutorials | Signals only; require T1/T2 corroboration |
| **T4** | Indirect/academic | Variable | AI agent papers, general CLI best practices | Theoretical grounding; never sole basis for recommendations |

### Tier Usage Rules

1. **Config change recommendations:** Require at least 1 T1 or 2 T2 sources.
2. **Feature flag guidance:** Require at least 1 T2 source.
3. **General tips:** T3 acceptable if clearly attributed.
4. **Never** recommend config changes based solely on T4 sources.

---

## Search Queries

Search per CLI with the CLI name plus the audited key or category, and restrict to the official domain or repository first (`site:github.com/openai/codex`, `site:github.com/anthropics/claude-code`, `site:github.com/google-gemini/gemini-cli`). Always run three queries: configuration reference, latest release notes, and breaking changes or deprecations since the config's last update.

---

## Freshness Management

### Staleness Thresholds

| Content type | Stale after | Action |
|--------------|-------------|--------|
| T1 sources (official docs) | 60 days | Re-verify; update citations |
| T2 sources (repo, blog) | 45 days | Re-verify; flag if outdated |
| T3 sources (community) | 30 days | Re-verify; consider removal |
| T4 sources (academic) | 180 days | Re-verify relevance |
| Config schema reference | 60 days | Refresh from latest release |

### Freshness Check Protocol

1. Record last-verified date for each source citation.
2. During FETCH phase, check all cited sources against staleness thresholds.
3. Flag stale sources for re-verification.
4. Remove sources that are no longer accessible (404, removed).

---

## Tracked Sources

| CLI | T1 | T2 |
|-----|----|----|
| Codex CLI | `developers.openai.com/codex/config-reference` (redirects to `learn.chatgpt.com/docs/config-file/config-reference`) | `github.com/openai/codex` |
| Antigravity CLI | Official docs page located by search; record its URL | `github.com/google-gemini/gemini-cli` |
| Claude Code | `code.claude.com/docs/en/` — `settings`, `settings-reference`, `env-vars`, `permissions`, `sandboxing`, `mcp`, `hooks`, `model-config`, `plugins`, `managed-settings`; page index at `code.claude.com/docs/llms.txt` | `github.com/anthropics/claude-code`, `anthropic.com/engineering` |

Record the date each source was read in the report's Sources table.
