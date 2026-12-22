# Contract Testing Patterns

Purpose: Use this file for consumer-driven contracts, event contracts, CI gates, and breaking-change evaluation in `CONTRACT` mode.

Pact DSL and broker CLI syntax are model-known; use the versions installed in the project.

## Contract Testing Overview

| Type | Direction | Tool | Best fit |
| --- | --- | --- | --- |
| Consumer-driven | Consumer -> Provider | Pact | internal HTTP APIs |
| Provider-driven | Provider -> Consumer | OpenAPI + validation | public APIs |
| Bi-directional | both | Pact + schema validation | mixed ownership models |
| Event contract | Publisher -> Subscriber | Pact / AsyncAPI | messaging and event streams |

## Consumer Test Rules

- Match on type (`like`), not literal values, unless the consumer depends on the exact value; over-constrained matchers break on harmless provider changes.
- Every interaction names a provider state, and the provider test sets that state up explicitly.
- Assert on the consumer's own parsed result, not on the raw mock response.
- Provider verification runs with the provider version set to the commit SHA and publishes results only from CI.

## CI Integration

### Pact Broker Workflow

```text
Consumer CI:                    Provider CI:
1. Run consumer tests      ->   1. Pull pacts from broker
2. Generate pact files     ->   2. Verify against provider
3. Publish to broker       ->   3. Publish verification results
4. can-i-deploy            ->   4. can-i-deploy
5. Deploy consumer         ->   5. Deploy provider
```

Pass broker URL and token from the secret store. The gate is `can-i-deploy --to-environment <env>` with the version set to the commit SHA; it blocks both consumer and provider deploys.

## Breaking Change Detection

| Change | Breaking? | Detection |
| --- | --- | --- |
| Add optional field | No | safe |
| Add required field | Yes | provider or consumer verification fails |
| Remove field | Yes if consumed | consumer contract fails |
| Change field type | Yes | both sides fail |
| Change enum values | Maybe | depends on consumer assumptions |
| Change URL path | Yes | consumer contract fails |
| Add new endpoint | No | safe |

## Versioning Strategy

- Run `can-i-deploy` before every deployment.
- Publish pacts with branch and environment metadata.
- Use pending pacts for new interactions.
- Re-verify provider contracts whenever pacts change.
