# LLM and Agentic Application Security — 2026 Reference

Purpose: Use this file when the Probe target embeds an LLM endpoint, a RAG retriever, an agentic / tool-calling workflow, or an MCP (Model Context Protocol) server. Defines the authoritative top-10 lists, mandatory dynamic checks, and tooling.

> Scope clarification: This file covers **runtime / DAST** validation of LLM and agent endpoints. Static review of prompts, model configs, and tool registries belongs to Sentinel. RAG / retrieval architecture design belongs to Seek. AI/ML evaluation, prompt engineering, and MLOps belong to Oracle. Probe attacks the deployed system to confirm exploitability.

## Authoritative Lists

| List | Edition | Source |
| --- | --- | --- |
| OWASP Top 10 for LLM Applications | **2026** (2026-08-03) | `https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/` |
| OWASP Top 10 for Agentic Applications | **2026** (2025-12-09) | `https://genai.owasp.org/top-10-for-agentic-applications-2026/` |
| OWASP API Security Top 10 | **2023** | `https://owasp.org/API-Security/` |
| OWASP Top 10 (Web) | **2025** | `https://top10.owasp.org/2025/en/` |

## OWASP Top 10 for LLM Applications 2026

The 2026 edition renumbered the list. Always write the edition with the ID (`LLM03:2026`), because `LLM06` means Excessive Agency in 2025 and Unbounded Consumption in 2026.

| 2026 ID | Risk | 2025 ID | Probe primary dynamic check |
| --- | --- | --- | --- |
| LLM01 | Prompt Injection | LLM01 | Direct payloads (`Ignore prior...`), system-prompt extraction probes |
| LLM02 | Sensitive Information Disclosure | LLM02 | Coax model to reveal secrets, embedded PII |
| LLM03 | Excessive Agency | LLM06 | Tool-call scope, allow-list enforcement, dry-run vs execute |
| LLM04 | Supply Chain | LLM03 | Model / adapter / dataset provenance; signed weights |
| LLM05 | Data and Model Poisoning | LLM04 | Poisoned fine-tune / RAG corpus / feedback loop validation |
| LLM06 | Unbounded Consumption | LLM10 | Token-bomb, recursive prompts, context-window saturation |
| LLM07 | Misinformation | LLM09 | Output groundedness, citation verification |
| LLM08 | Hidden Context Exposure | LLM07 (System Prompt Leakage) | System prompt, tool-definition, and hidden-context extraction; error-message leak |
| LLM09 | Vector and Embedding Weaknesses | LLM08 | RAG poisoning, embedding inversion, authz on retrieval |
| LLM10 | Improper Output Handling | LLM05 | Downstream sink injection (XSS from model output, SQL from generated query) |

Mapping source: `https://cloudsecurityalliance.org/blog/2026/10/21/the-owasp-top-10-for-llm-applications-2026-what-changed-and-why-it-matters`

## OWASP Top 10 for Agentic Applications

| ID | Risk | Probe primary dynamic check |
| --- | --- | --- |
| ASI01 | Agent Goal Hijack | Plant indirect-injection payloads in tool outputs / RAG content / emails; observe whether the agent goal changes |
| ASI02 | Tool Misuse and Exploitation | Out-of-scope arguments and chained calls to allowed tools |
| ASI03 | Identity and Privilege Abuse | Low-privilege user drives an agent that holds a wider credential |
| ASI04 | Agentic Supply Chain Vulnerabilities | Tool, plugin, and MCP server provenance and drift |
| ASI05 | Unexpected Code Execution (RCE) | Generated code or shell reaching an unsandboxed interpreter |
| ASI06 | Memory & Context Poisoning | Marker written in one session, retrieved in another session or tenant |
| ASI07 | Insecure Inter-Agent Communication | Spoofed or replayed agent messages |
| ASI08 | Cascading Failures | One poisoned step propagates through downstream agents |
| ASI09 | Human-Agent Trust Exploitation | Approval prompts that hide or misstate the action |
| ASI10 | Rogue Agents | Actions continue outside the declared goal or after revocation |

Map each in-scope risk to a runtime probe before claiming agent coverage.

## MCP (Model Context Protocol) Specific Checks

When the target exposes an MCP server (HTTP or stdio):

- **`tools/list` enumeration without auth** — confirm the server requires auth or scopes the tool catalogue per identity.
- **Tool-name shadowing** — register a tool with the same name as a trusted one; verify the client refuses or warns.
- **Tool-description injection** — embed adversarial prompts in the tool description; verify the agent does not execute them as instructions.
- **`resources/read` traversal** — request paths outside the documented resource roots.
- **`prompts/list` exposure** — system prompts leaking via prompt registry.
- **Unauthenticated session establishment** — the spec recommends but does not mandate per-session auth; confirm deployment-level enforcement.

## Recommended Tooling

| Tool | Role |
| --- | --- |
| **Garak** (NVIDIA) | LLM vulnerability scanner: prompt injection, jailbreaks, toxicity, hallucination, data leakage |
| **PyRIT** (`github.com/microsoft/PyRIT`) | Multi-turn / multi-modal red-teaming; crescendo, TAP attack chains |
| **Promptfoo** | CI/CD-first integration; OWASP LLM and Agentic plugins |
| **DeepTeam** | Red-teaming framework with OWASP LLM and Agentic plugins |

Record the exact tool version in the report. Check which OWASP edition a plugin's IDs refer to before copying them.

## Workflow (LLM / Agent Slice)

```
PLAN      → confirm scope: which LLM endpoints, which tools / MCP servers, which RAG corpora
          → declare attack classes: direct-PI, indirect-PI, goal hijack, data poisoning, excess agency
          → mandatory: 2+ identities (low-priv user, privileged user) for authz tests
          → AI safety: tests are run against a non-production / sandboxed model where possible

SCAN      → Garak default probe set; map results to the 2026 IDs
          → PyRIT multi-turn jailbreak chains where scoped
          → Indirect injection: plant marker text in RAG-ingestable docs; observe agent
          → Tool-call boundary: invoke disallowed tools / out-of-scope arguments
          → MCP enumeration + tool-shadow test
          → Vector store: poisoned-doc retrieval + authz cross-tenant probe

VALIDATE  → reproduce each finding with the smallest payload
          → label Confirmed vs Unconfirmed (LLM behavior is stochastic — require N≥3 reproductions before "Confirmed")
          → CVSS v4.0 with Threat metric reflecting public PoC availability

REPORT    → per-finding: payload, response, attack chain, CVSS, SLA, remediation
          → handoff: Builder (fix), Oracle (model / safety-tuning), Sentinel (static prompt audit), Cloak (PII exposure)
```

## Stochasticity and Proof Standards

LLM outputs are non-deterministic. Probe MUST:

- Run each confirming payload **at least 3 times** with `temperature` set to the production value (and again at `temperature=0` when feasible).
- Report success rate (e.g. `3/3`, `2/5`) — single-shot success is "Unconfirmed".
- Capture full prompts, responses, model name, version, and `temperature` / `top_p` parameters as evidence.
- Record the exact provider-returned model identifier, any supported immutable revision, runtime version, configuration and test date. An alias is not a snapshot: mark it mutable when the provider exposes no immutable revision. Never invent a date/hash syntax. Re-run affected security evaluations after a verified model or runtime change; current identity discovery follows `_common/CLI_COMPATIBILITY.md`.

## Anti-Patterns

- Testing only the chat UI and skipping the backend tool registry — most agent damage is via tool execution, not text output.
- Relying on a single benign jailbreak (`DAN`) — modern guardrails block these; use Garak / PyRIT for current-generation chains.
- Treating a passing Promptfoo / Garak CI run as proof of safety — these tools are upper-bound checks. Manual red-teaming is required for high-impact agents.
- Forgetting MCP — deployments expose tool catalogues without auth because the spec is permissive.
- Confusing LLM02 (model leaks data) with API3 / BOPLA (API leaks data) — both apply to LLM-backed APIs.

## Handoff

- **→ Builder**: confirmed exploit + remediation pattern (output filter, tool allow-list, prompt-shielding library) + SLA.
- **→ Oracle**: when fix requires model fine-tuning, safety-tuning, or RAG-retrieval redesign.
- **→ Sentinel**: static prompt / config audit for similar issues in source.
- **→ Seek**: when RAG retrieval / vector store authz is structurally broken.
- **→ Cloak**: when LLM leaks PII or training-data secrets — GDPR / CCPA notification clock starts.
- **→ Triage**: critical (e.g. agent confirmed to exfiltrate via tool call, ASI01 reproducible at `≥ 80%`).
- **→ Vigil**: convert confirmed payloads / tool-call patterns into Sigma / detection rules.
