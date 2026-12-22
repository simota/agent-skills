# Framework Alternatives

Purpose: choosing a component catalog tool. Setup and story syntax for each tool is model-known; use the installed version's docs.

Keep the tool the project already uses. Before recommending a new one, check its latest release date and open framework-support issues.

## Decision Guide

| Choose | When | Give up |
|--------|------|---------|
| **Storybook** | Design system with documentation; designers review components; rich addon needs (a11y, Chromatic, Figma); multi-framework | Startup and build speed |
| **React Cosmos** | React-only, fast iteration, fixtures over stories, large component library | MDX docs, Chromatic, built-in interaction testing → `reference/react-cosmos.md` |
| **Histoire** | Vue or Svelte, native SFC stories, lightweight tooling with built-in controls | Storybook addon ecosystem |
| **Ladle** | React, Storybook too slow, near-instant startup, CSF-like format for easy migration | Most addons |

Combinations: Cosmos (dev) + Storybook (docs); Histoire (dev) + Storybook (docs). Designate one tool as primary to avoid drift.

## Framework Notes

- Svelte and Vue Storybook projects use CSF 3.0 with `satisfies Meta<typeof Component>`; Svelte also has native `.stories.svelte` files through `@storybook/addon-svelte-csf` and `defineMeta`.
- CSF Factories are React only (`SKILL.md` § Boundaries).

## Generated Stories

Whatever generates a story (an agent, Storybook's own generation, an addon), it must meet the same bar: controls derived from prop types, `tags: ['autodocs']`, at least three variants (default, loading/disabled, error), and a play function for interactive elements.
