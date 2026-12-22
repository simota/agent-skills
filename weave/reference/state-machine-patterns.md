# State Machine Patterns

**Purpose:** Pattern catalog and best practices for state machine design.
**Read when:** Designing an FSM, Statechart, or XState machine.

---

## Choosing a Model

Flat FSM for a simple toggle or enum. Statechart when states nest, run in parallel, or need history. XState v5 when the machine runs in a JS/TS process or needs actors.

XState v5: define with `setup({...}).createMachine()` and run with `createActor(machine, { input })`. The v4 `interpret()` and `Machine()` APIs are gone. [Source: [stately.ai/docs/setup](https://stately.ai/docs/setup)]

---

## State Design Principles

### 1. States are Nouns/Adjectives

```yaml
# Good
states: [idle, loading, loaded, error, cancelled]

# Bad - verbs describe events, not states
states: [load, cancel, submit, retry]
```

### 2. Events are Past Tense or Commands

```yaml
# Good
events: [SUBMIT, CANCEL, FETCH_SUCCESS, FETCH_FAILURE, TIMEOUT]

# Bad - ambiguous
events: [data, click, done]
```

### 3. Guard Conditions are Predicates

```yaml
guards:
  isAuthorized: "user.role === 'admin'"
  hasBalance: "account.balance >= amount"
  isRetryable: "retryCount < maxRetries"
```

---

## Specification Format

Write every machine in this YAML shape. Nested states go under `states` with their own `initial`; parallel regions use `type: parallel`.

```yaml
STATE_MACHINE:
  name: FetchWithRetry
  initial: idle
  context:
    retryCount: 0
    maxRetries: 3
  states:
    idle:
      on:
        FETCH:
          target: loading
          actions: [resetRetry]
    loading:
      invoke:
        src: fetchService
        onDone: { target: success }
        onError:
          - target: retrying
            guard: canRetry
          - target: failure
      on:
        CANCEL: { target: cancelled }
    retrying:
      entry: [incrementRetry, exponentialBackoff]
      after:
        BACKOFF_DELAY: { target: loading }
    success:
      type: final
    failure:
      on:
        RETRY: { target: loading, actions: [resetRetry] }
    cancelled:
      type: final
```

## Validation Algorithm

Run all three on every design and report the offending states, not only pass/fail:

- Reachability: breadth-first from `initial`; every unvisited state is an orphan.
- Deadlock: every non-final state has at least one outgoing transition.
- Determinism: when one state handles an event with several transitions, their guards must be mutually exclusive.

---

## Anti-Patterns

| Anti-Pattern | Problem | Solution |
|-------------|---------|----------|
| God State | A single state can transition to every other state | Introduce hierarchy to constrain transitions |
| Boolean Explosion | `isLoading && !isError && isRetrying` | Split into explicit states |
| Implicit State | State encoded in context variables | Define explicit state nodes |
| Missing Error States | No error handling | Define onError for every invoke |
| Orphan State | Unreachable states exist | Detect via reachability check |
