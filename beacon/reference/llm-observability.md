# LLM / AI Observability

> GenAI semantic conventions, agentic tracing, token cost tracking, prompt quality metrics, Grafana dashboard design, GenAI observability checklist

---

## 1. GenAI Semantic Conventions (OTel)

OpenTelemetry defines standardized attribute names for AI/LLM telemetry under the `gen_ai.*` namespace. The GenAI conventions moved out of the core semconv repository into `open-telemetry/semantic-conventions-genai` and are at Development status.

### Key Span Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `gen_ai.provider.name` | string | Provider name (e.g., `openai`, `anthropic`, `gcp.vertex_ai`). Replaced the deprecated `gen_ai.system` in v1.37; older instrumentations may still emit the old name, so match both while migrating |
| `gen_ai.operation.name` | string | Operation type (`chat`, `text_completion`, `embeddings`) |
| `gen_ai.request.model` | string | Requested model ID (e.g., `gpt-5.6`, `claude-opus-5`) |
| `gen_ai.response.model` | string | Model actually used in response |
| `gen_ai.usage.input_tokens` | int | Number of input/prompt tokens consumed |
| `gen_ai.usage.output_tokens` | int | Number of output/completion tokens generated |
| `gen_ai.request.temperature` | double | Sampling temperature |
| `gen_ai.request.max_tokens` | int | Token limit set in request |
| `gen_ai.response.finish_reasons` | string[] | Completion reason per choice (`stop`, `length`, `tool_calls`, `content_filter`) |
| `gen_ai.response.id` | string | Response identifier from provider |

### Key Metrics

| Metric | Unit | Description |
|--------|------|-------------|
| `gen_ai.client.token.usage` | `{token}` | Histogram of token usage per request (split by `gen_ai.token.type`: `input` / `output`) |
| `gen_ai.client.operation.duration` | `s` | Histogram of LLM call duration |
| `gen_ai.server.request.duration` | `s` | Server-side request duration (for self-hosted models) |
| `gen_ai.server.time_to_first_token` | `s` | Time from request to first token in streaming response |

### Attribute Cardinality Warning

Do NOT include prompt content or response content as span attributes — they are high-cardinality and may contain PII. Use span events instead for optional, sampled capture.

```python
# Correct: opt-in, sampled content capture on the v1.37+ event
# (the per-message gen_ai.content.prompt / gen_ai.content.completion events are deprecated)
span.add_event("gen_ai.client.inference.operation.details", {
    "gen_ai.input.messages": json.dumps(input_messages),
    "gen_ai.output.messages": json.dumps(output_messages),
})
```

---

## 2. Agentic Systems — Multi-Agent Tracing

### Span Chain Design

For multi-agent or tool-calling workflows, each agent invocation and tool call should be a child span.

```
Trace: user-request-abc123
├── Span: orchestrator.plan          [gen_ai.operation.name=chat]
│   ├── gen_ai.usage.input_tokens=450
│   └── gen_ai.usage.output_tokens=120
├── Span: tool.web_search            [kind=CLIENT]
│   └── duration=320ms
├── Span: agent.researcher.execute   [gen_ai.operation.name=chat]
│   ├── gen_ai.usage.input_tokens=1200
│   └── gen_ai.usage.output_tokens=380
└── Span: agent.builder.execute      [gen_ai.operation.name=chat]
    ├── gen_ai.usage.input_tokens=890
    └── gen_ai.usage.output_tokens=640
```

### Key Tracing Attributes for Agents

| Attribute | Description |
|-----------|-------------|
| `gen_ai.agent.name` | Agent identifier (e.g., `field`, `builder`) |
| `gen_ai.tool.name` | Tool name when invoking external tools |
| `gen_ai.tool.call.id` | Tool call identifier for correlation |
| `thread.id` | Session or conversation thread identifier |

### Context Propagation

Always propagate W3C TraceContext (`traceparent`, `tracestate`) headers when calling downstream agents or APIs. This ensures the full multi-agent workflow is visible as a single trace.

---

## 3. Token Cost Calculation Patterns

### Basic Formula

```
cost = (input_tokens / 1000) × input_price_per_1k
      + (output_tokens / 1000) × output_price_per_1k
```

### Provider Unit Price Reference (approximate, check current pricing)

Maintain a dated provider/model rate-card input instead of embedding mutable prices here. Verify official prices, billing units, service tier, context bands, cached input/write, batch and region; correlate usage with the actual model/run. `_common/CLI_COMPATIBILITY.md` identifies model availability, not billing entitlement. Unknown rates remain explicitly unverified and must not become a zero-cost dashboard series.

### OTel Cost Metric

The multipliers below are illustrative, not a verified current tariff. Supply a dated rate card before production use.

Derive cost as a computed metric in the collector or Grafana:

```yaml
# Prometheus recording rule example
# NOTE: per-token multipliers below (0.000002 / 0.000010) equal claude-sonnet-5's
# first-party list rate as of 2026-10 ($2.00 / $10.00 per 1M input / output
# tokens). Re-check the vendor pricing page before use; cache reads/writes and
# partner-platform (Bedrock / Vertex) rates differ.
- record: llm_request_cost_usd
  expr: |
    (
      gen_ai_client_token_usage_sum{gen_ai_token_type="input", gen_ai_provider_name="anthropic", gen_ai_request_model="claude-sonnet-5"}
      * 0.000002
    ) + (
      gen_ai_client_token_usage_sum{gen_ai_token_type="output", gen_ai_provider_name="anthropic", gen_ai_request_model="claude-sonnet-5"}
      * 0.000010
    )
```

### Budget Alert Pattern

```yaml
# Alert when daily LLM cost exceeds $50
- alert: LLMDailyCostBudgetExceeded
  expr: |
    increase(llm_request_cost_usd[24h]) > 50
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "LLM daily cost budget exceeded"
    runbook: "https://runbooks.internal/llm-cost-alert"
```

---

## 4. Prompt Quality Metrics

### Key Metrics to Track

| Metric | Description | Collection Method |
|--------|-------------|-------------------|
| **Hallucination rate** | Proportion of responses containing factual errors | LLM-as-judge evaluation pipeline |
| **Relevance score** | How relevant the response is to the input intent | Embedding cosine similarity or LLM scoring |
| **Faithfulness** | Whether the response is grounded in provided context (RAG) | RAG evaluation framework (RAGAS, DeepEval) |
| **Latency P50/P95/P99** | Response time distribution | `gen_ai.client.operation.duration` histogram |
| **Refusal rate** | Proportion of requests refused by content filter | `gen_ai.response.finish_reasons` contains `content_filter` |
| **Tool call success rate** | Success ratio of agent tool invocations | Custom span attribute + error flag |
| **Retry rate** | How often LLM calls are retried due to errors | Custom counter |

### LLM-as-Judge Evaluation Pattern

```python
# Async evaluation pipeline — do not block production path
async def evaluate_response_quality(
    input: str,
    response: str,
    trace_id: str,
) -> None:
    score = await judge_llm.evaluate(
        criteria=["relevance", "accuracy", "completeness"],
        input=input,
        response=response,
    )
    # Push to metrics backend
    metrics.histogram("llm.quality.relevance", score.relevance, tags={"trace_id": trace_id})
    metrics.histogram("llm.quality.accuracy", score.accuracy, tags={"trace_id": trace_id})
```

---

## 5. Grafana Dashboard Design for LLM

### Panel Layout

```
Row 1: Overview
  ├── Total requests/min (stat)
  ├── P95 latency (stat)
  ├── Error rate % (stat)
  └── Estimated cost today (stat + trend)

Row 2: Token Usage
  ├── Input tokens/min by model (time series)
  ├── Output tokens/min by model (time series)
  └── Token ratio (output/input) — indicates verbosity (gauge)

Row 3: Quality & Reliability
  ├── Finish reasons distribution (pie chart)
  ├── Refusal rate trend (time series)
  └── Tool call success rate by tool (bar chart)

Row 4: Cost Analysis
  ├── Cost by model (time series stacked)
  ├── Cost by user/tenant (table, top 10)
  └── Projected monthly cost (stat + budget threshold line)

Row 5: Traces
  └── Tempo trace explorer link filtered by gen_ai.provider.name
```

### Key Grafana Variables

```yaml
variables:
  - name: gen_ai_provider_name
    query: label_values(gen_ai_client_token_usage_sum, gen_ai_provider_name)
  - name: model
    query: label_values(gen_ai_client_token_usage_sum{gen_ai_provider_name="$gen_ai_provider_name"}, gen_ai_request_model)
  - name: environment
    query: label_values(gen_ai_client_token_usage_sum, environment)
```

---

## 6. GenAI Observability Checklist

### Instrumentation

- [ ] OTel SDK initialized before any LLM client import
- [ ] `gen_ai.*` semantic conventions applied to all LLM calls
- [ ] W3C TraceContext propagated to downstream agents
- [ ] Token usage (`input_tokens`, `output_tokens`) recorded per request
- [ ] Finish reason captured on all responses
- [ ] Error spans recorded with `error.type` for 4xx/5xx/timeout

### Metrics & Alerting

- [ ] `gen_ai.client.operation.duration` histogram with P50/P95/P99 SLOs defined
- [ ] `gen_ai.client.token.usage` tracked by model and token type
- [ ] Cost metric derived and dashboarded
- [ ] Daily/monthly cost budget alert configured
- [ ] High error rate alert (`> 5%` for 5 minutes)
- [ ] High latency alert (P95 > SLO threshold)

### Privacy & Security

- [ ] Prompt/completion content NOT stored as span attributes in production
- [ ] PII/PHI redacted before any telemetry export
- [ ] Content logging is opt-in and subject to data retention policy
- [ ] API keys never appear in telemetry

### Cost Optimization

- [ ] Model selection reviewed: use smaller model for simple tasks
- [ ] Prompt length monitored and optimized (track input token trend)
- [ ] Caching strategy evaluated for repeated queries
- [ ] Token budget set per user/tenant if multi-tenant

---

**Source:** [OTel GenAI Semantic Conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) · [OTel AI Agent Observability](https://opentelemetry.io/blog/2025/ai-agent-observability/) · [Grafana LLM Observability](https://grafana.com/docs/grafana-cloud/monitor-applications/llm-observability/)
