# Diagram Tools Comparison

Purpose: Read this when Mermaid is not sufficient and you need to choose another diagram format or tool.

## Comparison

| Tool | Best For | Tradeoff |
|------|----------|----------|
| Mermaid | Default docs-native diagrams | Limited pixel-level control |
| draw.io | Editable diagrams, workshops, handoff artifacts | XML overhead; no PlantUML import ([migration guide](https://www.drawio.com/blog/plantuml-to-mermaid)) |
| D2 | Layout-heavy text diagrams; ASCII render output supported | Extra toolchain. [Docs](https://d2lang.com/) |
| PlantUML | UML-heavy diagrams | Less native in modern docs flows; not importable into draw.io |
| Structurizr | C4 at scale | Stronger setup dependency |
| Kroki | Unified rendering API for 25+ formats (Mermaid, D2, PlantUML, BPMN, etc.) | External service dependency |
| Excalidraw | Hand-drawn collaborative whiteboards; embeddable via `@excalidraw/excalidraw` (ESM) | Not suitable for formal docs |
| tldraw | Infinite-canvas SDK; `@tldraw/mermaid` converts Mermaid to native shapes ([SDK 5.0](https://tldraw.dev/blog/tldraw-sdk-5-0)) | React-only; not text-based DSL |
| ASCII | Terminal/comments/accessibility fallback | Low visual density |

## Selection Rules

- Use Mermaid by default.
- Use draw.io when the user needs editable output. Migrate PlantUML sources to Mermaid or draw.io XML first.
- Use D2 or PlantUML only when the user explicitly requests them or their feature set solves a real limitation.
- Use Structurizr when the task is large-scale C4 architecture and the environment already supports it.
- Use Excalidraw when hand-drawn collaborative whiteboard output is required and the target is a React/web app.
- Use the tldraw SDK when building an interactive infinite-canvas app.
- Use ASCII for plain text, comments, or fallback.

## D2 Advanced Features

D2 offers layout engines (dagre default, ELK, commercial TALA), layers for abstraction levels, scenarios for behavioral variants, animation, tooltips, and multi-file imports with variables.

### When to consider D2 over Mermaid

- `100+` nodes where layout quality matters — D2 with ELK/TALA handles dense graphs better. TALA is optimized for architecture diagrams; ELK for port-heavy node-link diagrams.
- Layout control is the primary concern (precise positioning, edge routing).
- Multi-file composition is needed (imports, variables, reusable components).
- Multi-perspective views are needed — D2 layers separate abstraction levels in one file; scenarios overlay behavioral variants.
- **Stay with Mermaid** when: GitHub/GitLab native rendering matters, team familiarity is higher, or the diagram is `<50` nodes.

## Architecture-as-Code Pattern

Store diagram source (DSL) in Git alongside code; CI renders on change and docs pick up the output.

### Canvas role

Canvas generates and updates the DSL files. CI/CD rendering and deployment are project-side concerns.

### Recommended structure

```
docs/diagrams/
├── system-context.mmd      # Mermaid source
├── data-flow.mmd
├── deployment.d2           # D2 source (when needed)
└── README.md               # Index and rendering instructions
```

### Rendering

`mmdc -i input.mmd -o output.svg` for Mermaid, `d2 input.d2 output.svg` for D2, Kroki for one endpoint across formats. Pin the renderer version in CI (`mermaid-v11-advanced.md`).
