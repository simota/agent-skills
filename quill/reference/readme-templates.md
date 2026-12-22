# README Structure Contract

Purpose: Read this when Quill must create or repair README structure for a library, application, or CLI project. Markdown layout is model-known; section order lives in `documentation-patterns.md` § README Section Ordering.

## Rules

1. State what the project is and the canonical install or start command in the first 10 lines. Readers and AI agents that truncate must not have to guess it.
2. Derive every command, version floor, port, script, and environment variable from the repository (`package.json`, lockfile, CI, `.env.example`). Never copy placeholder prerequisites.
3. Document API and configuration in tables: name, type, default, description. Mark required values.

## Required Content by Project Type

| Type | Must have |
|------|-----------|
| Library / package | install, smallest runnable example, public API, configuration, license |
| Application | prerequisites with version floors, clone-to-running steps, environment setup, scripts, deployment link |
| CLI | install and one-off run, command syntax, options per command, config file, exit behavior when scripts depend on it |

## `llms.txt` Companion

Add `llms.txt` (and `llms-full.txt`) only when the project publishes hosted docs or the user asks for it. List the title, a one-sentence summary, and links to the quick start, API reference, migration guide, and examples. Regenerate it in the release build; a stale file misleads agents. It has no effect on search ranking.
