# Mermaid Version Reference

Purpose: Read this when a diagram depends on the Mermaid version, on layout or look options, or on renderer compatibility.

## Renderer Rule

The renderer decides the syntax, not the latest release. Find the version used by the target (`package.json`, `mmdc --version`, or the host's documentation; an `info` diagram prints it) before using anything in the table. When the version is unknown, stay with flowchart, sequence, class, state, ER, gantt, pie, and git graph, and use the `-beta` keyword form.

## Version-Gated Features

| Feature | Minimum Version | Keyword / note |
|---------|-----------------|----------------|
| Architecture diagrams | `v11.1.0+` | `architecture-beta` |
| Semantic shapes | `v11.3.0+` | `A@{ shape: rect }` |
| Per-edge curves | `v11.10.0+` | Give the edge an ID, then set its `curve` |
| Kanban / Packet / Block / Radar / Treemap / hand-drawn look | `v11+` | `treemap-beta`, `radar-beta` before v13 |
| Venn / Ishikawa | `v11.12.3+` | `venn-beta`, `ishikawa-beta` before v13 |
| TreeView / Wardley map | `v11.14.0+` | `treeView-beta`, `wardley-beta` before v13 |
| Bare keywords (`venn`, `ishikawa`, `wardley`, `treeView`, `radar`, `treemap`) | `v13+` | The `-beta` aliases still work |

Sources: [Mermaid releases](https://github.com/mermaid-js/mermaid/releases) · [Venn](https://mermaid.js.org/syntax/venn.html) · [Ishikawa](https://mermaid.js.org/syntax/ishikawa.html) · [Wardley](https://mermaid.js.org/syntax/wardley.html) · [TreeView](https://mermaid.js.org/syntax/treeView.html)

## v12 and v13 Upgrade Traps

- **Default layout is ELK** (v12) for flowchart, state, class, ER, requirement, and use-case diagrams, so existing diagrams change shape. `layout: dagre` restores the old layout.
- **Default theme is `redux-color` and default look is `neo`** (v12) for most diagram types. Pin `theme` and `look` when the output must stay stable across renderers.
- `flowchart.defaultRenderer` is ignored since v12. Use the top-level `layout` option.
- v13 no longer discovers plugins automatically, runs click callbacks only with `securityLevel: 'loose'`, and turns HTML labels off under `'stricter'`.

Previous defaults: `layout: dagre`, `theme: default`, `look: classic` ([v12.0.0 notes](https://newreleases.io/project/github/mermaid-js/mermaid/release/mermaid@12.0.0)).

## Configuration Rule

- Prefer frontmatter config.
- Treat old `%%{init:}%%` directives as legacy and avoid them in new output.

```mermaid
---
config:
  layout: elk
  theme: neutral
  look: handDrawn
  flowchart:
    curve: basis
---
flowchart LR
    A --> B
```

## Look and Curves

- `look: handDrawn` fits early design sessions, RFC drafts, and ideation artifacts. Do not use it for formal documentation, production runbooks, or API specs.
- Limit a diagram to 2 edge-curve styles (for example `basis` for the main flow, `step` for error paths).

## ELK Guidance

Before v12, request ELK explicitly when the graph approaches `100+` nodes or layout overlap is severe, and only if the renderer bundles it.
