# Workflow Engine Selection Guide

**Purpose:** Selection guide for workflow engines.
**Read when:** Picking the right workflow engine for a project.

---

## Engine Comparison Matrix

| Engine | Type | Language | Hosting | Durability | Complexity | Cost Model |
|--------|------|----------|---------|------------|------------|------------|
| Temporal | General | Go/Java/TS/Python | Self/Cloud | High | Medium-High | Self: infra, Cloud: per-action |
| AWS Step Functions | Serverless | ASL (JSON) | AWS | High | Medium | Per transition |
| Inngest | Event-driven | TS/Go/Python | Cloud/Self | High | Low-Medium | Per run |
| Restate | General | TS/Java/Go/Rust | Self/Cloud | High | Low-Medium | Infra only |
| DBOS Transact | General | TS/Python/Java/Go | Self/Cloud | High (Postgres-backed) | Low | Per execution |
| XState | Client-side / Node | TS/JS | N/A (in-process) | None (stateless) | Low-Medium | Free |
| Apache Airflow | Data pipeline | Python | Self/Cloud | Medium | Medium | Infra only |
| Prefect | Data pipeline | Python | Self/Cloud | Medium | Low-Medium | Per task |

> **Note:** Cadence (Uber's predecessor to Temporal) is effectively superseded by Temporal for new projects. Source: [temporal.io](https://temporal.io/blog/what-is-durable-execution)

---

## Selection Decision Tree

```
What kind of workflow is it?
├── Frontend / in-process state management
│   └── XState v5 (Actor model, createActor)
├── Data pipeline / ETL
│   ├── Python-heavy → Airflow or Prefect
│   └── Stream integration → Kafka Streams (see Stream agent)
├── Serverless / event-driven
│   ├── AWS-only → Step Functions
│   └── Multi-cloud / Next.js → Inngest or Trigger.dev
├── AI agent workflows (durable execution)
│   ├── LangGraph — stateful graph-based agents, human-in-the-loop
│   ├── Temporal + OpenAI Agents SDK — durable long-running agents
│   └── DBOS + OpenAI Agents SDK — Postgres-backed durable agents
└── General business workflow
    ├── Already on AWS → Step Functions
    ├── Want minimal infra overhead + Postgres only → DBOS Transact
    ├── Want durable async/await with service-boundary isolation → Restate
    ├── Multi-cloud / high availability
    │   ├── Want managed service → Temporal Cloud
    │   └── Self-hosting OK → Temporal OSS
    └── Simple event chain → Inngest
```

---

## Selection Traps

- Step Functions: Standard workflows are exactly-once and long-running; Express are high-volume and at-least-once, so every Express task must be idempotent.
- Restate and DBOS need no separate orchestrator cluster. DBOS checkpoints into Postgres, so it fits only when Postgres is already operated.
- XState keeps state in process. Persist the actor snapshot yourself or choose a durable engine.
- BPMN needs: choose Camunda 8 (Zeebe) for new projects; Camunda 7 is in maintenance mode. Model timeouts with boundary timer + escalation events, never with error events.
- Template defaults for activities and tasks: explicit timeout, bounded attempts, backoff rate 2.0, and a non-retryable error list for business errors.

---

## Non-Functional Requirements Checklist

Non-functional requirements to verify during selection:

| Requirement | Question |
|-------------|----------|
| Durability | Can a workflow resume if the process crashes mid-execution? |
| Scalability | What is the concurrency ceiling? Does it scale out? |
| Observability | Are execution-state visibility, logs, and metrics sufficient? |
| Cost | Cost projection based on execution count and transition count |
| Latency | Latency requirements between steps |
| Vendor lock-in | Degree of dependency on a specific cloud vendor |
| Team skill | Fit with the team's existing skill set |
| Community | Community activity and documentation quality |
