# AI/LLM API Design Patterns

> Design patterns for APIs that expose AI/LLM capabilities — streaming, tool use, structured output, and safety.
>
> Contract inputs: OpenAPI 3.2 `itemSchema` for streaming bodies, provider structured-output mode, and least agency on every exposed tool (OWASP Agentic ASI01). Example model IDs are placeholders: resolve a supported, authorized stable ID through `_common/CLI_COMPATIBILITY.md` before executing.

---

## Streaming Response Pattern (SSE)

### Streaming Design Rules

| Rule | Description |
|------|-------------|
| Headers | `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `X-Accel-Buffering: no` |
| Terminate explicitly | End with the provider's documented completion event (for example `response.completed`); do not infer completion from a closed socket |
| Include event IDs | `id:` field on each event enables client-side reconnect with `Last-Event-ID` |
| Heartbeat events | Send `: keep-alive` comment lines every 15s to prevent proxy/load balancer timeouts |
| Error mid-stream | Send `data: {"type":"error","error":{"type":"server_error","message":"..."}}` then close stream |
| OpenAPI spec | Document each SSE event with `itemSchema` on `text/event-stream` instead of prose |

---

## Tool Use / Function Calling

### Best Practices

1. **Descriptions are prompts** — write `description` fields as instructions to the model, not documentation for humans. Specify when to call the tool and how to interpret the result.
2. **Narrow parameter schemas** — use `enum`, `minimum`, `maximum`, `pattern` to constrain valid inputs. Broad schemas lead to hallucinated parameter values.
3. **Idempotent tools first** — prefer read-only tools; flag state-mutating tools with `"confirm_required": true` (custom extension) to prompt user confirmation before execution.
4. **Return structured data** — tool results should be JSON, not prose. The model parses the result; unstructured text increases hallucination risk.
5. **Design for parallel calls** — models may invoke multiple tools simultaneously; tool implementations must be safe to run concurrently.
6. **Namespace names by service** (`github_`, `slack_`) and put user-facing keywords in descriptions — once a catalog is searched rather than fully loaded, discoverability *is* the naming and description quality.
7. **Design for a searched catalog past ~10 tools** — tool-selection accuracy degrades past 30-50 available tools. Anthropic's tool search (`tool_search_tool_regex_20251119` / `_bm25_20251119`) plus `defer_loading: true` loads only the tools a request needs. Note that `defer_loading` controls *context entry*, not the wire: you still transmit every definition each request. Full contract, versioning semantics, and per-tool model support → `oracle/reference/advanced-tool-use.md`.

---

## Structured Output

**Schema conformance is not correctness.** Decode-time constraints guarantee shape, never meaning — a schema-valid record can name a price or a brand that appears nowhere in the input. Value correctness, evidence-span existence, and execution authorization are separate validators that run after parsing, not properties the schema buys. See `oracle/reference/evaluation-observability.md` ("schema validity says nothing about answer quality").

OpenAI strict-mode constraints (`strict: true`, enforced at request validation):
- `additionalProperties: false` on every object.
- All properties listed in `required`; mark optional fields by adding `null` to the type array.
- Subset of JSON Schema 2020-12 (no `oneOf` with conflicting types, no recursive `$ref` cycles).

### Structured Output Rules

| Rule | Description |
|------|-------------|
| Prefer `strict: true` when available | Use the provider's current structured-output mechanism and verify model support; Anthropic tool use provides analogous schema constraints. |
| Provide schema in prompt | Even with strict mode, include the target schema in the system prompt — models still hallucinate field semantics without context |
| Validate server-side | Never trust model output as schema-valid — always parse and validate with Zod/Pydantic before passing downstream (defense in depth, even with strict mode) |
| Handle partial JSON | Streaming structured output may arrive as partial JSON; buffer and parse only after the provider's documented completion event |
| Version your schemas | Include a `schema_version` field in output schemas; models may produce output with old field names after schema changes |

---

## Rate Limiting for AI APIs

AI APIs have unique cost dimensions that require multi-axis rate limiting.

| Dimension | Unit | Why It Matters |
|-----------|------|----------------|
| Requests per minute (RPM) | Count | Prevents API abuse and thundering herd |
| Input tokens per minute (TPM) | Tokens | Direct cost driver — long prompts consume quota fast |
| Output tokens per minute (TPM) | Tokens | Streaming output is billed per output token; unconstrained streaming can exhaust quota |
| Concurrent streams | Count | SSE connections hold server resources; limit per user/org |

Report request and token quotas separately in the 429 response so the client knows which axis to back off on. Header and body contract → `rate-limit-patterns.md`.

---

## Error Handling

AI API errors require distinct handling from standard REST errors due to partial streaming and model-specific failure modes.

### Error Handling Rules

1. **Distinguish error types**: `invalid_request_error` (4xx, fix the request), `authentication_error` (401, check API key), `rate_limit_error` (429, backoff), `api_error` (5xx, retry with exponential backoff).
2. **Handle stream interruption**: If a stream stops without the documented completion event, treat it as `api_error` — do not present partial output as complete to the user.
3. **Content filter errors**: `content_policy_violation` errors should be surfaced to users with a user-friendly message; do not silently retry — log for safety review.
4. **Token budget errors**: Return `context_length_exceeded` with the actual and maximum token counts to help clients truncate inputs correctly.
