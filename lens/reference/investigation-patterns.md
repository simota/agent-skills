# Investigation Patterns Reference

## Pattern Selection Guide

| User Question Type | Applicable Pattern | Investigation Depth |
|-------------------|-------------------|-------------------|
| "Does X exist?" | Feature Discovery | Surface |
| "How does X work?" | Flow Tracing | Moderate-Deep |
| "What is the structure of X?" | Structure Mapping | Moderate |
| "Where does data go?" | Data Flow | Deep |
| 「どんな技術を使ってる？」 | Convention Discovery | Surface-Moderate |
| 「このリポジトリを理解したい」 | Full Onboarding | All patterns combined |

---

## Pattern 1: Feature Discovery (機能探索)

### When
- "Does authentication exist?"
- "Is there a payment integration?"
- "Do we have email sending?"

### Search Strategy

1. Domain and technical keywords plus file patterns.
2. Dedicated directories, files, and config references (`.env` keys).
3. Verification: package manifest and import usage count.
4. Implementation depth: Full / Partial / Stub / Config-only.

### Confidence Scoring

| Evidence Count | Evidence Types | Confidence |
|---------------|---------------|------------|
| 5+ | Multi-layer (files + deps + config) | High |
| 3-4 | Two layers | Medium |
| 1-2 | Single layer | Low |
| 0 | None | Not Found |

---

## Pattern 2: Flow Tracing (フロー追跡)

### When
- "How does user registration work?"
- "What happens when an order is placed?"
- "Trace the login flow"

### Tracing Strategy

1. Find the entry point (HTTP route, CLI command, event listener, UI handler, cron) with the detected framework's own routing convention.
2. Trace the happy path; record each step as `[file:line] → [action] → [next]`, with branching points and external calls.
3. Trace error paths: try/catch, validation failures, guard clauses, error middleware.
4. List side effects: logging, events, cache, notifications, metrics.

---

## Pattern 3: Structure Mapping (構造把握)

### When
- "What's the architecture of this project?"
- "How are modules organized?"
- "What layers does this app have?"

### Mapping Strategy

1. Top-level scan: directories, README, manifest, `src/` entry structure.
2. Layer detection: MVC, Clean/Hexagonal, feature-based, layered, flat, hybrid, or monorepo.
3. Module catalog: file count and types, exported symbols, internal helpers, test presence, cross-module dependencies.
4. Convention extraction: naming, file organization, imports, test structure.

---

## Pattern 4: Data Flow (データフロー追跡)

### When
- "Where is user data stored?"
- "How does order data flow through the system?"
- "What happens to uploaded files?"

### Tracing Strategy

1. Find the type definition and the schema/migration files.
2. Trace the lifecycle: creation → validation → storage → retrieval → transformation → output.
3. Map the boundaries: input (request → domain model), storage (domain model → entity), output (domain model → DTO), external (internal model → external API format).

---

## Pattern 5: Convention Discovery (規約発見)

### When
- "What technologies does this project use?"
- "What patterns should I follow?"
- "How do I add a new endpoint?"

### Discovery Strategy

1. Manifest analysis: dependencies and versions, scripts, configuration files, CI/CD definitions.
2. Pattern sampling: **3 representative files per layer**; record consistency, deviations, and implicit rules.
3. Convention catalog: file and function naming, directory structure, import ordering, error handling, testing.

---

## Combining Patterns (Full Onboarding)

For "understand this repository" requests, combine patterns in order:

```
1. Convention Discovery (5 min)  → Tech stack and patterns
2. Structure Mapping (10 min)    → Module boundaries
3. Feature Discovery (5 min)     → Key feature inventory
4. Flow Tracing (15 min)         → 2-3 core flows
5. Report Generation (5 min)     → Onboarding document
```

Total: ~40 minutes for a medium-sized codebase.
