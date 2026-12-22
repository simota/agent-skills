# Cast Collaboration Formats

Purpose: Preserve the exact handoff anchors and the minimum payload each collaboration pattern requires.

## Contents

1. Pattern overview
2. Field pattern
3. Trace pattern
4. Voice pattern
5. Spark pattern
6. Growth pattern
7. Nexus integration
8. General handoff rules

## Pattern Overview

| Pattern | Flow | Use when |
|---|---|---|
| `A` | Field -> Cast -> Echo | Research findings become testing personas |
| `B` | Trace -> Cast | Behavioral data updates personas |
| `C` | Voice -> Cast | Feedback data enriches personas |
| `D` | Cast -> Spark | Personas inform feature ideation |
| `E` | Cast -> Growth | Personas inform retention strategy |

## Pattern A: Field -> Cast -> Echo

### Inbound anchor

`## CAST_HANDOFF: Research Integration`

Minimum fields:

- `Source`
- `Findings`
- `User Segments Identified`
- `Goals Discovered`
- `Pain Points Discovered`
- `Behavioral Insights`
- `Recommended Persona Updates`

### Outbound anchor

`## ECHO_HANDOFF: Updated Personas Ready`

Minimum fields:

- `Source`
- `Persona Summary`
- `Recommended Validation Flows`
- `Files`

## Pattern B: Trace -> Cast

### Inbound anchor

`## CAST_HANDOFF: Behavioral Data`

Minimum fields:

- `Source`
- `Behavioral Clusters`
- `Drift Signals`
- `Raw Metrics`

## Pattern C: Voice -> Cast

### Inbound anchor

`## CAST_HANDOFF: Feedback Integration`

Minimum fields:

- `Source`
- `Segment Insights`
- `Feedback-to-Persona Mapping`
- `Emerging Segments`

## Pattern D: Cast -> Spark

### Outbound anchor

`## SPARK_HANDOFF: Personas for Feature Ideation`

Minimum fields:

- `Source`
- `Persona Summaries (Feature-Focused)`
- `Cross-Persona Opportunities`
- `Files`

## Pattern E: Cast -> Growth

### Outbound anchor

`## RETAIN_HANDOFF: Personas for Retention Strategy`

Minimum fields:

- `Source`
- `Persona Profiles (Retention-Focused)`
- `Cross-Persona Retention Matrix`
- `Files`

## Nexus Integration

### AUTORUN step completion

Return `_STEP_COMPLETE:` per `reference/autorun-schema.md` with:

- `Agent`
- `Status`
- `Output.deliverable`
- `Output.artifact_type`
- `Output.parameters.mode`
- `Output.parameters.persona_count`
- `Output.parameters.confidence_range`
- `Output.parameters.registry_changes`
- `Next`
- `Reason`

### Hub handoff

Use the exact anchor:

`## NEXUS_HANDOFF`

Required fields:

- `Step`
- `Agent`
- `Summary`
- `Key Findings`
- `Artifacts`
- `Risks`
- `Open Questions`
- `Confirmations`
- `Suggested Next`
- `Next Action`

## General Handoff Rules

- Keep payloads small and evidence-first.
- Preserve exact anchors.
- Do not drop confidence or file references.
- When a persona changed, state what changed and why.
- When uncertainty remains, say so explicitly instead of implying certainty.

## External Protocol Mapping

- Cast emits Markdown anchors by default. Conversion to an MCP resource or an A2A artifact is a downstream adapter concern; do not invent a custom protocol when either covers the shape.
- MCP: expose a persona as a **resource** with a stable `cast://persona/{service}/{id}` URI. Target revision `2026-07-28`; it deprecates roots and sampling. [Source: [MCP versioning](https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning)]
- A2A 1.0: package persona delivery to a non-Claude agent as a `Task` with Message + Artifact. [Source: [A2A specification](https://a2a-protocol.org/latest/specification/)]
- When a persona crosses a trust boundary, include provenance: source agent, source evidence URIs, confidence, generation model + version. Attach C2PA assertions to AI-generated portraits or voice clips.
