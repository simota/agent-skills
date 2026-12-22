# Visual Regression Testing

Purpose: `vrt` Recipe contract — tool choice, stability rules, and baseline handling for Storybook and React Cosmos. Playwright and Storybook configuration syntax is model-known.

## Tool Choice

| Tool | Cost | Storybook | Cosmos | Best For |
|------|------|-----------|--------|----------|
| **Chromatic** | Paid (free tier) | Native | ❌ | Design systems, zero-config CI → `reference/chromatic-platform.md` |
| **Applitools Eyes** | Paid | Via SDK | — | Cross-browser / cross-device at scale |
| **Playwright** | Free | Story iframe URLs | Via export | Budget-conscious, CI-first |
| **Percy** | Paid | Via addon | ❌ | Enterprise |
| **Loki** | Free | Native | ❌ | Local testing |

Lost Pixel is not a choice for new work: the product is being sunset since [2026-04-22](https://www.lost-pixel.com/blog/lost-pixel-team-is-joining-figma). Move existing users to one of the tools above and re-approve the baselines.

Paid tools need approval first (`SKILL.md` § Boundaries). On Storybook 9+, evaluate the built-in visual testing before adding an external tool.

## Playwright Rules

- Test the **built** Storybook (`storybook-static`), one screenshot per `/iframe.html?id=<story-id>`, and derive the story list from `index.json` so new stories are covered automatically.
- Starting tolerance: `maxDiffPixels: 100`, `threshold: 0.2`. Tighten per component; never widen globally to silence one story.
- Generate baselines in the same container image CI uses. Baselines from a developer's OS differ in font rendering.
- Upload actual, expected and diff images as artifacts on failure.
- Cover hover/focus, dark mode, and mobile / tablet / desktop widths for layout-sensitive components.

## Inclusion Tags

`tags: ['visual-test']` on the component includes it; `tags: ['!visual-test']` on a story excludes it (animation, non-deterministic content). Run with the tag filter of the installed runner.

## Baseline Workflow

1. First run captures the baseline; review it before committing — it can lock in an existing bug.
2. Local run catches regressions during development.
3. PR check compares against the baseline and fails on unexpected change.
4. A reviewer accepts or rejects each diff.
5. An accepted change updates the baseline in the same PR as the code that caused it.

## Runner

Vite-based projects run stories as tests with `@storybook/addon-vitest`; `@storybook/test-runner` stays only for Webpack-based projects.
