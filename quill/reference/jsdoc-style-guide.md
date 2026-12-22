# JSDoc/TSDoc Style Delta

Purpose: Read this when Quill is writing JSDoc/TSDoc tags or checking code-comment style. Tag syntax is model-known; this file keeps the local contract.

## Tag Contract

- Tag order: `@param` → `@returns` → `@throws` → `@example` → `@see` → `@deprecated`.
- `@param` states constraints and defaults that the type does not show (range, unit, format), never a restatement of the name.
- `@returns` states the failure value (`null`, empty, error result). `@throws` names each error type, its trigger, and whether it is retryable.
- `@example` shows the common path only. Write two examples only when two usage shapes are genuinely common.
- `@deprecated` names the replacement and the removal version.
- In TypeScript, omit JSDoc types; the signature is the source of truth.
- Interface members document semantics: ID format and origin, enum-member meaning, timestamp format.

## Accept / Reject

| Comment | Verdict |
|---------|---------|
| `Creates a user` / `@param name - the name` on `createUser(name)` | Reject: noise |
| `Falls back to the standard rate when region is unrecognized` with `@see` to the rate source | Accept: business rule and evidence |
| `unique ID from Auth0 (not database ID)` | Accept: prevents a real mix-up |
| Comment that no longer matches the code | Fix or remove at once |

## AI Consumers

Coding agents pull TSDoc directly into context and reproduce `@example` verbatim. Put the failure contract in `@returns` / `@throws`, not in prose, because agents choose error handling from those tags.
