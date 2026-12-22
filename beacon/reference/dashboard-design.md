# Dashboard Design Reference

Dashboard hierarchy, audience types, panel limits, and sprawl prevention. Provision dashboards as code from shared templates.

---

## Dashboard Frameworks

RED for request-driven services, USE for resources, Golden Signals as the frame: signal selection rules live in `golden-signals.md`.

### Profiles Panel

Reserve a panel for continuous CPU / allocation profiles anchored to the same time window as the RED panels. A Service Detail dashboard hands the on-call engineer a **flame graph that auto-scopes to the failing span** when they click an outlier on the latency panel; without that link, profiling does not change incident response time. Signal status and tool choice: `opentelemetry-best-practices.md` → "Fleet, Zero-Code, and Profiling Rules".

---

## Dashboard Hierarchy

```
Level 1: Executive Overview (SLO status, budget remaining)
    └── Level 2: Service Overview (RED per service)
        └── Level 3: Service Detail (endpoints, dependencies)
            └── Level 4: Debug (traces, logs, resource detail)
```

### Dashboard Types

| Type | Audience | Refresh | Content |
|------|----------|---------|---------|
| **SLO Overview** | Leadership | 5min | SLO status, budget burn |
| **Service Health** | On-call | 30s | RED metrics, dependencies |
| **Deployment** | Engineers | 10s | Canary metrics, rollback triggers |
| **Capacity** | Platform team | 1h | Resource usage, projections |
| **Business** | Product | 5min | Conversion, revenue, engagement |

---

## Panel Design Guidelines

| Guideline | Reason |
|-----------|--------|
| **Red = bad, green = good** | Universal understanding |
| **Left axis = primary metric** | Natural reading order |
| **Annotations for deploys** | Correlate changes with metrics |
| **SLO threshold lines** | Visual reference for targets |
| **Time range: 1h default** | Recent context without noise |
| **Max 4 panels per row** | Readability on standard screens |

## Dashboard Sprawl Prevention

```
Anti-patterns:
  x  L2-level detail in on-call dashboards (too much noise)
  x  Each team creating custom-format dashboards (no single source of truth)
  x  20+ panels per dashboard (cognitive overload)
  x  Graphs without context (unclear what "normal" looks like)

Countermeasures:
  - Enforce L0/L1/L2 hierarchy for all new dashboards
  - Use shared templates (Jsonnet/Terraform) for consistency
  - Require level designation (L0/L1/L2) at creation time
  - Max 8-12 panels per dashboard
  - Include "what is normal" annotations on every graph
  - Quarterly dashboard audit: remove unused, consolidate duplicates
```
