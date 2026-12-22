# CLI Design Gates

**Purpose:** Pass/fail gates for flags, arguments, errors, output, help text, and interactive CLI flows. The reasoning behind them is [clig.dev](https://clig.dev/) and is model-known.
**Read when:** Auditing a CLI contract, debugging confusing command behavior, or hardening interface UX before release.

## Phase Mapping

1. BLUEPRINT: flag design (`CD-*`)
2. CAST: argument handling and help text
3. TEMPER: output and interactive mode (`IM-*`)
4. HARDEN: error handling and exit codes (`EM-*`)

## Flags

| ID | Gate |
|----|------|
| **CD-01** | 10+ short flags means namespace pollution; reserve short flags for frequent options |
| **CD-02** | Never accept secrets as flag values (`ps` exposes them); use stdin, env vars, or `--token-file` |
| **CD-03** | A flag means the same before and after a subcommand |
| **CD-04** | No implicit subcommand abbreviation; define explicit aliases |
| **CD-05** | 20+ flags on one command: split into subcommands or move options to config |
| **CD-06** | Ship `--help`, `--version`, `--verbose`, `--quiet`, `--no-color`, `--json` |
| **CD-07** | Every meaningful boolean flag has a `--no-xxx` form |

## Arguments

- 3+ positional arguments: convert the rest to flags.
- Detect a TTY on stdin; if input is required, say so and exit instead of waiting silently.
- Accept `-` wherever a file path is expected.
- An unknown subcommand fails with a `Did you mean ...?` hint. Never run the closest match.

## Errors

| ID | Gate |
|----|------|
| **EM-01** | Stack traces only behind `--debug` |
| **EM-02** | Every error says what failed, how to fix it, and where to read more |
| **EM-03** | Errors, warnings, and logs go to stderr |
| **EM-04** | No failure without a stderr message and a non-zero exit code |
| **EM-05** | Exit codes by category: `1` general, `2` usage, `126` permission, `127` missing command |

## Output And Help

- Machine-readable output behind `--json`; switch style on TTY detection; honor `NO_COLOR`.
- No spinners or progress bars outside a TTY; print line-based status.
- End with summary, status, and next action. The last visible lines are what users read.
- `-h` fits one screen; 2-3 real examples near the top; every public flag and env var is documented.

## Interactive Mode

| ID | Gate |
|----|------|
| **IM-01** | Never prompt when stdin is not a TTY; fail clearly or use a safe default |
| **IM-02** | `--yes` or `--no-input` bypasses every prompt |
| **IM-03** | Secret input is not echoed |
| **IM-04** | `Ctrl+C` during a prompt exits cleanly and restores the terminal |
| **IM-05** | Destructive prompts default to "no" or require a confirmation string |
