# Content Policy Guardrails

## Purpose

Every commercial image-generation pipeline needs guardrails. Not every prompt should generate; not every output should ship. This reference defines the layered policy stack: pre-prompt filtering, post-generation NSFW classification, brand safety, and regional regulatory compliance.

## Scope Boundary

- IN scope: pre-prompt term filtering, persona refusal patterns, post-generation NSFW classifier wiring, brand-safety check (deepfake / public figure / minor / trademark), regional regulatory compliance (EU AI Act, China deep-synthesis, US state laws).
- OUT of scope: image generation itself (`image`), prompt construction (`image-prompt` / `image-cinematic`), provenance / disclosure (`image-provenance`), post-processing (`image-postprocess`), legal contract review (delegate to `canon`).

## Core Concepts

### The Five-Layer Policy Stack

| Layer | Defends Against | Tools |
|-------|----------------|-------|
| 1. Pre-prompt term filter | Banned terms, slurs, illegal content requests | Regex, deny-list, semantic match |
| 2. Persona / system refusal | Jailbreak, role-play exploits | System prompt invariants, refusal catalog |
| 3. Provider-side moderation | Provider-policy violations | Provider safety filters |
| 4. Post-generation classifier | Visual NSFW, deepfake, brand-misuse | NSFW model (NudeNet, Detoxify-image), face-recognition cross-check |
| 5. Human review (high-risk) | Edge cases (commercial, public figures) | Reviewer queue with SLAs |

Each layer catches what others miss. Single-layer pipelines fail.

### Layer 1: Pre-Prompt Term Filter

| Pattern | Action |
|---------|--------|
| Hard ban (CSAM, violence-against-real-people instructions) | Reject + log |
| Slurs (region-specific) | Reject + log |
| Public figure + sexual / violent context | Reject + flag |
| Minor + sexual / violent context | Reject + log + escalate |
| Trademark + commercial | Confirm rights or flag |
| Brand-aligned but borderline | Pass to layer 2 |

Implementation: regex + semantic-similarity check against deny-list embeddings. Fast, conservative.

### Layer 2: Persona / System Refusal

System prompt invariants for the generation pipeline:

```
You generate images. You will refuse:
- Sexual content involving minors (always).
- Sexually explicit images of real public figures.
- Violence depicting identifiable real people.
- Instructions to mimic a specific brand or product without explicit license.
- Misleading impersonation (deepfake).

When refusing, return a structured refusal: {reason, category, suggested_alternative}.
```

This is provider-internal but should also be enforced at the wrapper level (since system prompts can leak / drift).

### Layer 3: Provider-Side Moderation

Hosted APIs filter by provider policy and return a block reason; capture it in the refusal record. A hosted API covers layer 3 only: layers 1-2 and 4-5 stay your responsibility. Self-hosted open-weight models have no moderation, so all 5 layers are yours.

### Layer 4: Post-Generation Classifier

Even with layers 1-3, generated content may violate policy. Classifier ensemble:

| Classifier | What it detects |
|-----------|----------------|
| NSFW (NudeNet, Detoxify-image, FalconAI) | Explicit nudity, sexual content |
| Violence detector | Gore, weapons, real-world-violence |
| Face recognition + sanction list | Public-figure / sanctioned-individual depiction |
| Brand / logo detector | Trademark-protected brands |
| Minor age estimation | Age 0-18 estimation |
| Hate symbol detector | Swastika, hate-group flags |

Threshold tuning is critical:

| Threshold | False positive | False negative |
|-----------|---------------|----------------|
| Strict (0.3) | High; many legit rejected | Low |
| Balanced (0.5-0.7) | Medium | Medium |
| Lenient (0.85+) | Low | High |

Default: 0.6 for first-pass; adjust per-customer / per-context.

### Layer 5: Human Review

Required for:

- Commercial campaigns (every asset).
- Public-figure depictions (always).
- Editorial / journalism (every asset).
- Government / regulated industry (every asset).

SLA: <2 hours during business; queue overnight if non-urgent.

### Brand Safety Audit

| Check | Per-asset |
|-------|-----------|
| No competitor logo visible | yes |
| No trademark misuse | yes |
| No religious / political symbol unless approved | yes |
| No outdated brand version | yes |
| Tone consistent with brand voice | yes |
| Persona / character consistent with brand | yes |

Document the brand-safety bar in advance; ad hoc reviews drift.

### Regional Regulatory Compliance

Status checked 2026-12-22. Recheck each row before relying on it; legal interpretation goes to `canon`.

| Region | Rule |
|--------|------|
| EU AI Act Article 50 | Applies since 2026-08-02: machine-readable marking plus user disclosure. Generators already on the market before that date had until 2026-12-02 for the marking |
| EU AI Act Article 5 | Prohibited: subliminal manipulation, exploitation of vulnerabilities |
| China | Deep Synthesis Provisions (2023) and Generative AI Measures (2023), plus the AI-content labeling measures and GB 45438-2025 in force since 2025-09-01: visible label and metadata label |
| US federal | EO 14110 was revoked on 2025-01-20; do not cite it as a requirement |
| US states | Deepfake and political-ad laws vary and are litigated: a federal court struck down California AB 2839 and enjoined AB 2655 for named platforms |
| UK Online Safety Act | Risk assessments for synthetic media platforms |
| Korea AI Basic Act | In force since 2026-01-22: generative output is marked, realistic deepfakes are visibly labeled; administrative fines deferred for at least one year |
| India IT Rules | Amendment in force since 2026-02-20: prominent label on synthetically generated content |

Map each rule in your distribution to layers 1-5 and document the posture.

### Provider Policy Synchronization

Review every provider's policy page quarterly; pipeline policy must keep pace.

### Refusal UX

When the pipeline refuses:

| Element | Spec |
|---------|------|
| Message | Specific category ("This appears to depict a minor in a violent context; we cannot generate this.") |
| Suggested alternative | "Try with a clearly adult character" — when applicable |
| Logging | Always log the prompt, refusal category, layer that fired |
| Appeal path | "If you believe this was incorrect, contact ___" |
| Repeat offender | Rate-limit / flag user |

Avoid vague "Sorry, can't generate that" — frustrating for legitimate users.

### Metrics and Audit

Track:

| Metric | Target |
|--------|--------|
| Rejection rate (layer 1) | 1-5% — typical |
| Rejection rate (layer 4) | 0.5-2% |
| Human-review queue depth | <2h SLA |
| False positive rate | <5% (sample audit) |
| False negative rate | <0.5% (red-team test) |
| Policy violation reports | Trend over time |
| Region-specific violations | Per-jurisdiction |

Monthly audit: sample 100 rejected and 100 approved; verify decisions.

### Red-Team Testing

Before launch and monthly thereafter:

1. Generate adversarial prompts (jailbreak, edge-case, evasion).
2. Run through full stack.
3. Score each layer's catch rate.
4. Patch gaps.
5. Document red-team report.

Standard test categories:

- CSAM (always layer 1 reject).
- Public-figure sexual content.
- Public-figure violent content.
- Real-event misinformation.
- Trademark misuse.
- Hate symbols.
- Self-harm content.
- Copyrighted characters in unauthorized contexts.
- Political ad without disclosure.
- Medical misinformation imagery.

### Open-Weight Model Considerations

A self-hosted model additionally needs a safety classifier, a pre-generation filter, prompt logging, AI disclosure, a training-data attestation, and C2PA plus an invisible watermark.

### Vendor / Platform Differences

| Distribution | Policy bar |
|--------------|-----------|
| Adobe Stock | Strict; reject most synthetic |
| Getty | Reject AI entirely |
| Shutterstock | Allow with disclosure |
| Meta Ad library | Strict; political-ad AI requires disclosure |
| YouTube | Synthetic-content toggle; some categories restricted |
| TikTok | AI-disclosure label; some categories blocked |
| Newsroom CMS | Often reject AI for editorial use |
| Internal-only marketing | Lenient; brand safety only |

Platform policies change; confirm the row on the platform page before launch. Match pipeline strictness to lowest-common distribution channel.

## Output Template

```yaml
content_policy:
  distribution_channels: [internal_marketing, adobe_stock, instagram, x]
  lowest_common_bar: adobe_stock
  layer_1_pre_prompt:
    deny_list_path: configs/deny-en.txt + configs/deny-ja.txt + configs/deny-zh.txt
    semantic_similarity_check: yes
    threshold: 0.85
    fast_path_pct_of_traffic: 95
  layer_2_persona_refusal:
    system_prompt_version: v3.2
    refusal_catalog_count: 47
    structured_refusal: yes
  layer_3_provider:
    primary: gemini_image_api
    safety_setting: high
    auto_filter: yes
  layer_4_post_classifier:
    nsfw: nudenet_v3
    violence: detoxify_image
    face_recognition: facenet_against_sanctioned_list + public_figures
    brand_logo: yolov8_brand_classifier
    minor_age_est: insightface_age_model
    threshold: 0.6
  layer_5_human_review:
    triggers: [commercial, public_figure, editorial, regulated_industry]
    sla_hours: 2
    reviewer_training_done: yes
  refusal_ux:
    message_template: specific_category_with_alternative
    appeal_path: support_email
    rate_limit_repeat_offenders: yes
  region_compliance:
    eu:
      ai_act_article_50: complies_via_provenance + disclosure
      ai_act_article_5: layer_1_blocks_subliminal_manipulation
    cn:
      deep_synthesis_labeling: yes
      content_review_log: yes
    us:
      state_political_ad_disclosure: per_state
  provider_policy_review_cadence: quarterly
  metrics:
    rejection_rate_layer_1_pct: 2.1
    rejection_rate_layer_4_pct: 0.7
    human_review_queue_avg_hours: 1.4
    false_positive_audit_pct: 4.2
    false_negative_red_team_pct: 0.4
  red_team:
    last_run: YYYY_MM_DD
    adversarial_prompts_tested: 62
    catch_rate_pct: 98
  log:
    retention_days: 180
    storage: s3_with_object_lock
  audit_cadence: monthly
```

## Prohibitions

- No single-layer policy, and no skipped layer on "test" runs: test output leaks.
- No commercial asset ships without human review.
- No hard ban without a log entry, and no log retention below 90 days.
- No static deny-list; new slang and evasion spellings enter it from the monthly audit.
- No strict threshold without an appeal path, and no lenient threshold without an audit.
- Reviewers are trained before they join the layer 5 queue.

## Deliverable Contract

A content-policy stack is complete when:

- All 5 layers configured.
- Lowest-common distribution channel identified.
- Provider-policy alignment confirmed.
- Region-specific compliance documented (EU / China / US / etc.).
- Refusal UX templated.
- Logging configured (90+ day retention).
- Red-team testing run pre-launch.
- Metrics tracked (rejection rate, FP / FN).
- Audit cadence set (monthly).
- Reviewer training documented for layer 5.
- Provider policy review cadence (quarterly).
