# Voice Multi-Channel Feedback Synthesis

Purpose: Use this file when feedback must be merged across surveys, support, reviews, social channels, interviews, or sales notes.

## Source Inventory

| Channel | Type | Typical collection method | Priority |
|---------|------|---------------------------|----------|
| NPS Survey | Quantitative | email or in-app | Primary |
| CES Survey | Quantitative | post-action | Primary |
| CSAT Survey | Quantitative | touchpoint prompt | Primary |
| In-app Widget | Qualitative | always-on | High |
| Support Tickets | Qualitative | Zendesk, Intercom | High |
| Exit Survey | Qualitative | cancellation flow | High |
| App Store Reviews | Public | API or export | Medium |
| G2 / Capterra | Public | API or scraping | Medium |
| Social Media | Public | monitoring tools | Monitor |
| Sales Calls | Qualitative | CRM notes | Medium |
| User Interviews | Qualitative | scheduled research | Low volume, high value |

## Unified Taxonomy

Apply the same tags across all sources.

| Dimension | Allowed values |
|-----------|----------------|
| `Category` | `bug`, `feature`, `ux`, `performance`, `pricing`, `support`, `praise`, `other` |
| `Sentiment` | `positive (+1)`, `neutral (0)`, `negative (-1)` |
| `Urgency` | `critical`, `high`, `medium`, `low` |
| `Segment` | `enterprise`, `pro`, `starter`, `free`, `trial` |
| `Journey Stage` | `awareness`, `consideration`, `onboarding`, `active`, `at-risk`, `churned` |
| `Impact` | `revenue`, `retention`, `satisfaction`, `efficiency` |

## Normalization Contract

```typescript
interface UnifiedFeedback {
  id: string;
  source: 'nps' | 'ces' | 'csat' | 'widget' | 'support' | 'exit' | 'review' | 'social' | 'sales' | 'interview';
  originalId: string;
  content: string;
  category: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  sentimentScore: number;
  urgency: 'critical' | 'high' | 'medium' | 'low';
  segment: string;
  journeyStage: string;
  npsScore?: number;
  cesScore?: number;
  csatScore?: number;
  userId?: string;
  userMRR?: number;
  timestamp: string;
  keywords: string[];
  actionable: boolean;
  themes: string[];
}
```

## Priority Scoring

Themes that appear across multiple channels carry more weight than single-channel anecdotes.

```text
priorityScore = frequency * (revenueImpact / 1000) * (1 - sentimentImpact)
```

Use the score to rank issues after normalization, not before.

## Multi-Channel Feedback Report: [Period]

```markdown
## Multi-Channel Feedback Report: [Period]

### Executive Summary
| Metric | Value | vs Previous | Trend |
|--------|-------|-------------|-------|
| Total Feedback | [N] | [+/-X%] | Up/Down/Flat |
| Avg Sentiment | [X.X] | [+/-X] | Up/Down/Flat |
| NPS | [X] | [+/-X] | Up/Down/Flat |
| CES | [X.X] | [+/-X] | Up/Down/Flat |
| CSAT | [X%] | [+/-X%] | Up/Down/Flat |

### Volume by Channel
| Channel | Count | % of Total | Sentiment | Key Theme |
|---------|-------|------------|-----------|-----------|
| NPS Survey | [N] | [X%] | [+/-X] | [Theme] |
| CES Survey | [N] | [X%] | [+/-X] | [Theme] |
| In-app Widget | [N] | [X%] | [+/-X] | [Theme] |
| Support Tickets | [N] | [X%] | [+/-X] | [Theme] |
| App Reviews | [N] | [X%] | [+/-X] | [Theme] |
| Social | [N] | [X%] | [+/-X] | [Theme] |

### Cross-Channel Theme Analysis
| Theme | NPS | CES | Widget | Support | Reviews | Total | Priority |
|-------|-----|-----|--------|---------|---------|-------|----------|
| [Theme 1] | [N] | [N] | [N] | [N] | [N] | [Sum] | P1 |

### Prioritized Issues
| Rank | Issue | Frequency | Revenue Impact | Sentiment | Action |
|------|-------|-----------|----------------|-----------|--------|
| 1 | [Issue] | [N] | $[X] at risk | [-X.X] | [Action] |

### Segment-Specific Insights
| Segment | Volume | Top Issue | Sentiment | Action |
|---------|--------|-----------|-----------|--------|
| Enterprise | [N] | [Issue] | [+/-X] | [Action] |

### Journey Stage Analysis
| Stage | Volume | Sentiment | Top Concern | Handoff |
|-------|--------|-----------|-------------|---------|
| Onboarding | [N] | [+/-X] | [Issue] | -> Echo |
| Active | [N] | [+/-X] | [Issue] | -> Roadmap |
| At-Risk | [N] | [+/-X] | [Issue] | -> Growth |
| Churned | [N] | [+/-X] | [Issue] | -> Compete |
```

## Handoff Heuristics

- Route repeated churn-risk themes to `Growth`.
- Route repeated feature demand with evidence to `Spark`.
- Route competitor mentions or switching reasons to `Compete`.
- Route bug clusters to `Scout`.
- Route metric gaps or dashboard needs to `Pulse`.

## LLM Classification at Scale

- Use few-shot LLMs for aspect and opinion-term extraction, and a fine-tuned compact model for per-aspect sentiment when volume makes cost or latency matter.
- Build a confusion matrix per channel: misclassification patterns differ between support tickets, app reviews, and NPS verbatims.

---

## Market and Regulatory Context

**NPS benchmarks**: read the current edition of the Retently (https://www.retently.com/blog/good-net-promoter-score/) or CustomerGauge B2B (https://customergauge.com/blog/b2b-nps-benchmarks-tying-revenue-to-your-experience-program) report, and always cite the edition year — scores drift 2-5 points annually.

**VoC platform and micro-survey selection**: shortlist from the current Gartner VoC Magic Quadrant or the tools already in the stack. Choose a micro-survey tool after a 2-week pilot with an A/B test before scaling; require behavioral targeting and recontact-interval controls.

**GDPR for feedback pipelines** (whenever respondents are EU residents): collect only feedback necessary for the stated purpose; disclose that LLM classification is applied to verbatim responses; honour subject opt-out from automated profiling. The EU Digital Omnibus amendments to the AI Act are in force since July 2026 ([Orrick](https://www.orrick.com/en/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes)), but its GDPR part is a proposal: do not rely on its "legitimate interest for AI training" clause as a legal basis.
