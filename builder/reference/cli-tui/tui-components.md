# TUI Framework Selection

**Purpose:** Framework choice and version traps for prompts, rich output, and full-screen TUIs. Component code (spinners, menus, tables) is model-known.
**Read when:** Adding terminal interactivity, rich output, or a full-screen TUI to a CLI.

Reuse the repository's existing prompt and output libraries first. Check the installed major version before writing code: every framework below changed its API across majors.

## Full TUI Framework Selection

| Factor | Ink (Node.js) | Ratatui (Rust) | Bubble Tea (Go) | Textual (Python) |
|--------|---------------|----------------|-----------------|------------------|
| **Architecture** | React component tree (Yoga Flexbox) | Immediate-mode rendering | Elm Architecture (Model-Update-View) | Widget tree (CSS-like styling) |
| **Best for** | Node.js CLIs with rich interactivity | High-frequency dashboards, log monitors, editors, embedded (`no_std`) | Standard CLI tools, rapid development | Data science tools, prototyping |
| **Current major** | v8 | v0.30 | v2 | v8 |
| **Source** | [releases](https://github.com/vadimdemedes/ink/releases) | [v0.30](https://ratatui.rs/highlights/v030/) | [v2](https://github.com/charmbracelet/bubbletea/discussions/1374) | [docs](https://textual.textualize.io/) |

## Version Traps

- **Ink v8** requires React 19.3+. `minWidth` / `maxWidth` on `Box` accept numbers only. Stream types no longer expose `columns` / `rows`; use `useWindowSize()`. `useInput` no longer delivers unrecognized control sequences such as mouse reports. v7 already required Node.js 22.
- **Bubble Tea v2** uses the import path `charm.land/bubbletea/v2`. `View()` returns a `tea.View` struct instead of `string`; window title and cursor control are fields on that struct, not commands. Keyboard and mouse APIs were restructured. Do not mix v1 patterns with the v2 import.
- **Ratatui v0.30** is split into workspace crates (`ratatui-core`, `ratatui-widgets`); `ratatui::run()` replaces manual setup and teardown.
- **Go prompts:** `AlecAivazis/survey` was archived 2024-04-19. Use `bubbletea` or `huh` for new code.

## Rules

- A full-screen TUI restores the terminal on panic, error, and signal.
- Non-TTY runs fall back to line-based output; the gates are in `cli-design-anti-patterns.md`.
- Bubble Tea v2 batches frames with synchronized output (mode 2026) on supporting terminals; other frameworks depend on the backend.
