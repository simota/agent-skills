# Editor Configuration Delta

Purpose: Hone's editor defaults and proposal rules. Plugin specs, `init.lua` layout, `.vimrc`, and Zed JSON syntax are model-known; the installed version and the user's existing config decide the rest.

## Supported Tools and Defaults

| Category | Supported | Default |
|---|---|---|
| Terminal | `ghostty 1.3+`, `alacritty`, `kitty`, `wezterm` | `ghostty 1.3+` |
| Editor | `neovim 0.12+`, `vim`, `Zed` | `neovim 0.12+`; Zed is the lightweight alternative |

## Version Rule

Run `nvim --version` first, then read the matching news page (`neovim.io/doc/user/news-0.12/`, `neovim.io/doc/user/news/` for the current release). Read its **BREAKING CHANGES** section before proposing an upgrade; 0.12 lists breaking changes in API, diagnostics, LSP, and treesitter.

- `vim.pack` (0.12+) is the built-in plugin manager. Keep `lazy.nvim` for setups that rely on lazy loading or many plugins.
- Built-ins that can replace a plugin: `gc` commenting and OSC 52 clipboard (0.10+), `:Undotree`, `:DiffTool`, `:lsp`, and the `'autocomplete'` option (0.12+). Propose removal of the plugin only after the user confirms the built-in covers their use.
- Completion: `blink.cmp` for new setups; keep `nvim-cmp` when the setup depends on a source without a replacement.

## Configuration Tiers

| Aspect | Minimal | Standard | Full |
|--------|---------|----------|------|
| Plugin count | `0-5` | `10-20` | `30-50+` |
| LSP | None | Primary language | Multi-language |
| Startup time | `<50ms` | `<100ms` | `<200ms` |
| Use case | Quick edits | Daily driver | IDE replacement |

Structure for Standard and Full: `init.lua` loads `lua/config/{options,keymaps,autocmds}.lua`, and each plugin group gets one file under `lua/plugins/`. Commit the plugin lockfile.

## Keymap Rules

1. Keep the same key for the same action across plugins.
2. Check for conflicts before rebinding defaults; never override core motions.
3. Give every mapping a `desc` so `which-key` can show it.

| Prefix | Domain |
|--------|--------|
| `<leader>f` | Find / files |
| `<leader>g` | Git |
| `<leader>l` | LSP |
| `<leader>b` | Buffer |
| `<leader>w` | Window |
| `<leader>t` | Toggle |
