# Diagram Templates Reference

Purpose: Read this when you need a fast, syntax-safe starter for a common diagram family.

Syntax for flowchart, sequence, state, class, ER, journey, mind map, gantt, git graph, and pie is model-known; only version-gated families have starters here. Check the renderer version first (`mermaid-v11-advanced.md`).

## Selection Matrix

| Diagram | Use For |
|---------|---------|
| Flowchart | Control flow, business process, API routes |
| Sequence | Interactions over time |
| State | Lifecycle or state transitions |
| Class | Types and dependencies |
| ER | Database structure |
| Journey | User or DX experience |
| Mind Map | Concepts or hierarchy |
| Gantt | Schedule and dependencies |
| Git Graph | Branch or merge history |
| Pie Chart | Ratios or composition |
| Architecture | Service topology, infrastructure layout |
| Block | Grid layouts, structured compositions |
| Kanban | Task boards, workflow columns |
| Sankey | Flow volumes, resource distribution |
| XY Chart | Bar/line data visualization |
| Radar | Multi-axis capability comparison |
| Treemap | Hierarchical proportional areas |
| Venn | Set overlap and intersection visualization (v11.12.3+) |
| Ishikawa | Cause-and-effect / fishbone / root-cause analysis (v11.12.3+) |
| Wardley Map | Business strategy value-chain and component-evolution map (v11.14.0+) |

## Architecture

```mermaid
architecture-beta
    group api(cloud)[API Layer]

    service gateway(internet)[Gateway] in api
    service auth(server)[Auth] in api
    service db(database)[Database]

    gateway:R --> L:auth
    auth:R --> L:db
```

## Block

```mermaid
block-beta
    columns 3
    a["Frontend"] b["API"] c["Database"]
    d["CDN"]:3
```

## Kanban

```mermaid
kanban
    column1[Todo]
        task1[Design API]
        task2[Write tests]
    column2[In Progress]
        task3[Implement auth]
    column3[Done]
        task4[Setup CI]
```

## Sankey

```mermaid
sankey-beta

Source A,Target X,30
Source A,Target Y,20
Source B,Target Y,15
Source B,Target Z,35
```

## XY Chart

```mermaid
xychart-beta
    title "Monthly Revenue"
    x-axis [Jan, Feb, Mar, Apr, May]
    y-axis "Revenue (USD)" 0 --> 5000
    bar [1200, 1800, 2400, 3200, 4100]
    line [1000, 1600, 2200, 3000, 3800]
```

## Radar

```mermaid
radar-beta
    title "Team Skills"
    axis Frontend, Backend, DevOps, Testing, Design
    curve a["Alice"] { 4, 5, 2, 3, 3 }
    curve b["Bob"] { 2, 3, 5, 4, 2 }
```

## Treemap

```mermaid
treemap-beta
"Repository"
    "src": 90
    "tests": 25
    "docs": 15
```

## Venn (v11.12.3+)

```mermaid
venn-beta
  set Backend
  set Frontend
  union Backend,Frontend
```

## Ishikawa / Fishbone (v11.12.3+)

The first line is the effect; indentation builds the causes.

```mermaid
ishikawa-beta
    High Error Rate
        People
            Insufficient training
        Process
            No code review
        Technology
            Legacy dependencies
```

## TreeView (v11.14.0+)

```mermaid
treeView-beta
    my-project/
        src/
            index.js
        package.json
```

## Wardley Map (v11.14.0+)

```mermaid
wardley-beta
    title API Platform Strategy
    anchor User [0.95, 0.63]
    component API Gateway [0.68, 0.46]
    component Auth Service [0.55, 0.37]
    User -> API Gateway
    API Gateway -> Auth Service
```

## draw.io Note

Use `reference/drawio-specs.md` when XML structure, IDs, edge routing, or layout control matters.
