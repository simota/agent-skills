# Figma Token Sync

Purpose: Use this reference when syncing Figma variables or Token Studio with code, generating DTCG tokens, or automating token diffs in CI.

> **Baseline.** Adopt the **W3C Design Tokens Community Group (DTCG) stable format** as the on-disk source of truth — `$value` / `$type` / `$description` / `$extensions` with the `$`-prefix discipline (spec reached first stable version on 2025-10-28). The Figma side uses **Figma Variables** for simple flows and **Tokens Studio** when you need GitHub sync, multi-platform export, or CI/CD wiring. Style Dictionary v5+ and Terrazzo read DTCG files. See `token-system.md` for the broader framing.

## Contents

- Sync workflow
- Figma variables structure
- Style Dictionary configuration
- Token Studio workflow
- CI/CD automation
- Manual sync
- Token diff report

## Token Sync Workflow

1. Define or update variables in Figma.
2. Export in DTCG-compatible form.
3. Transform tokens into code artifacts.
4. Verify diffs and dark-mode behavior.
5. Run visual regression when token changes affect UI surfaces.

## Figma Variables Structure

Rules:

- Preserve primitive vs semantic separation.
- Prefer a single source of truth per team or repo.
- Keep dark-mode tokens explicit instead of embedding theme ambiguity.
- For Token Studio, keep sets clearly separated, such as `global`, `light`, and `dark`.

## Style Dictionary Configuration

### Style Dictionary v5

```js
export default {
  source: ["tokens/**/*.json"],
  preprocessors: ["tokens-studio"],
  platforms: {
    css: {
      transformGroup: "css",
      buildPath: "dist/css/",
      files: [{ destination: "tokens.css", format: "css/variables", options: { outputReferences: true } }]
    }
  }
};
```


## Token Studio For Figma

### Plugin Setup

- Organize token sets by primitive, semantic, and component scope.
- Keep theme variants explicit.
- Sync via Git when the team expects code-first review.

### Git Sync

- Commit token source files, not only generated assets.
- Review token diffs like code.
- Tag breaking token changes with the lifecycle and semver context.

## CI/CD Automation

Rules:

- Build generated assets deterministically.
- Review token diffs before publishing.
- Pair token sync with visual regression when UI output changes.

## Manual Sync

1. Export from Figma Variables or Token Studio.
2. Transform into CSS or framework artifacts.
3. Verify changed tokens and affected components.
4. Run visual regression or snapshot checks.

Common commands:

```sh
npx style-dictionary build
git diff src/styles/tokens.css
npm run test:visual
```

## Token Diff Report

```md
### Token Sync Report
- Source:
- Breaking Changes:
- New Tokens:
- Modified Tokens:
- Deprecated Tokens:
- Dark mode impact:
- Visual regression status:
- Action Required:
```

## Style Dictionary Version Notes

- v3 → v4 moved to ES modules, `new StyleDictionary()`, and async methods; hooks were renamed (`transformer` → `transform`, `formatter` → `format`). Migrate with `npx codemod styledictionary/4/migration-recipe`.
- v5 support for DTCG 2025.10 is still in progress ([status](https://styledictionary.com/info/dtcg/)). Before adopting object values for color or dimension, build one token of each type and check the output.

## Figma Variables Limits

- Modes per collection depend on the plan: Starter none, Professional 10, Organization 20, Enterprise unlimited with extended collections ([plans](https://help.figma.com/hc/en-us/articles/360040328273-Figma-plans-and-features)).
- Scope each variable to specific properties (fill, stroke, spacing) to prevent misuse.
- Variables from published libraries can be referenced in consuming files without breaking the chain.
- Sync with Git goes through the Variables REST API ([example workflows](https://github.com/figma/variables-github-action-example)) or a plugin such as Tokens Studio.
- Review AI-generated tokens against the existing architecture before accepting them: they often create duplicates or miss semantic intent.

## Figma Extended Collections (Enterprise, November 2025+)

Create brand/theme variants derived from existing collections:
```json
{
  "parentVariableCollectionId": "VariableCollectionId:1:1",
  "isExtension": true,
  "variableOverrides": {
    "VariableId:1:5": { "value": "#FF6B6B" }
  }
}
```

- `rootVariableCollectionId` (January 2026): returns the top-level ancestor collection node ID.
- Set `null` in an extended collection to fall back to the parent value.
- Variables REST API requires Enterprise org with Full seat access.
