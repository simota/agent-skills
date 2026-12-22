# Shell Configuration Delta

Purpose: Hone's shell layout, source order, startup targets, and plugin-manager choice for `zsh`, `fish`, and `bash`. Option names and alias syntax are model-known.

## Zsh Layout

```text
~/.config/zsh/
├── .zshrc              # Entry point — sources modules in order
├── env.zsh             # Environment variables (PATH, XDG, LANG)
├── options.zsh         # setopt / unsetopt
├── aliases.zsh         # Aliases
├── functions.zsh       # Custom functions
├── plugins.zsh         # Plugin manager config
├── completions.zsh     # Completion setup
├── keybindings.zsh     # bindkey settings
└── local.zsh           # Machine-specific, gitignored
```

- Set `ZDOTDIR="$XDG_CONFIG_HOME/zsh"` in `~/.zshenv`, not in `.zshrc`.
- Required source order: `env -> path -> plugins -> completions -> aliases -> local`. Preserve that dependency order when splitting or merging modules.
- Put variables shared by several shells in one file such as `~/.config/shell/env`.

## Startup Performance

Measure with `time zsh -i -c exit` and `zprof` before and after each change. In order of gain: lazy-load version managers or consolidate them in `mise`, run `compinit` once with a daily dump (`compinit -C` otherwise), remove unused plugins, cache `tool init` output.

Treat these as ideal shell-only targets for a tuned shell configuration. The broader operational gate stays in `shell-config-anti-patterns.md` § Measurement and Targets.

| Profile | Target | Acceptable |
|---------|--------|-----------|
| `Minimal` | `<50ms` | `<100ms` |
| `Standard` | `<100ms` | `<200ms` |
| `Power` | `<200ms` | `<400ms` |

## Plugin Managers

| Manager | Config | Lazy load | Choose when |
|---------|--------|-----------|-------------|
| `sheldon` | TOML | Yes (`defer` with `zsh-defer`) | Default for new setups |
| `zinit` | Zsh script | Yes (`turbo`) | Existing setup or fine-grained load control |
| `antidote` | Text file | Yes | Minimal plugin list |
| `oh-my-zsh` | Zsh script | No | Existing setup only (`SH-03`) |

## Portability

- Guard replacement aliases with `command -v` (`eza`, `bat`).
- `ls` color differs: GNU uses `--color=auto`, BSD (macOS) uses `-G`; test with `ls --color=auto / >/dev/null 2>&1`.
- Fish: use `set -gx`, `conf.d/`, and `abbr`; add a plugin manager only when the built-in highlighting and suggestions are insufficient.
- Bash: return early for non-interactive shells before any `eval "$(tool init bash)"`.
