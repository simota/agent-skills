# GEO (Generative Engine Optimization) — Field Guide

## Ground Rules

- **AI Overviews and AI Mode use the normal Search index.** A page must be indexed and eligible for a snippet. Google requires no special schema, no AI text file, and no content chunking, and it ignores `llms.txt` [Source: Google Search Central, https://developers.google.com/search/docs/appearance/ai-features].
- **Rank and citation are separate goals.** A #1 organic result does not guarantee a citation, so track both. Pages cited inside an AI Overview earn more clicks than uncited pages on the same SERP [Source: Search Engine Land, https://searchengineland.com/google-ai-overviews-hurt-click-through-rates-454428].
- **Content changes carry the measured effect.** The GEO paper (Aggarwal et al., SIGKDD 2024, arXiv:2311.09735) tested nine content strategies; adding statistics, citing sources, and adding quotations raised visibility by up to 40%. It did not test schema markup.
- Quote prevalence and CTR figures only from a study retrieved for the engagement, with its date. They moved by a factor of two within months.

## Four-signal framework

| Signal | Question | Tactics |
|--------|----------|---------|
| Retrievability | Can AI bots fetch the page? | robots.txt allows search/retrieval bots; SSR or static prerender of primary content; no JS-only gating |
| Extractability | Can AI parse a structured answer? | Direct-answer first 200 words; 120–180 words per H2; FAQ + HowTo + Article + ItemList stacked schema |
| Credibility | Are claims defensible? | 3–5 inline citations from authoritative sources per page; original data / statistics; author bio with credentials |
| Entity clarity | Are entities disambiguated? | Schema.org `@id` cross-references; consistent canonical naming; Organization + WebSite + sameAs links |

## AI crawler taxonomy

> **Training-bot blocks do not affect AI search citation. Search/retrieval-bot blocks remove you from AI search.** Audit both before changing robots.txt.

| Vendor | Training crawler (safe to block) | Search/retrieval bot (KEEP ALLOWED for citation) | User-initiated fetch |
|--------|----------------------------------|--------------------------------------------------|----------------------|
| OpenAI | `GPTBot` | `OAI-SearchBot` | `ChatGPT-User` (robots.txt may not apply) |
| Anthropic | `ClaudeBot` | `Claude-SearchBot` | `Claude-User` (honors robots.txt) |
| Google | `Google-Extended` | (Googlebot covers AIO/AI Mode) | `Google-NotebookLM`, `Google-Read-Aloud` |
| Perplexity | (none separate) | `PerplexityBot` | `Perplexity-User` |
| Apple | `Applebot-Extended` | `Applebot` | — |
| Meta | — | `meta-externalagent` | — |

Verify a vendor row at its own page before a robots.txt change: OpenAI `https://developers.openai.com/api/docs/bots`, Anthropic `https://support.claude.com/en/articles/8896518`. Check CDN/WAF rules and JS-only rendering too; they block retrieval bots more often than robots.txt does.

### llms.txt: **do not rely on it**

Google Search ignores it, and the major AI crawlers fetch HTML directly [Source: https://www.aeo.press/ai/the-state-of-llms-txt-in-2026]. Use robots.txt, canonical content, and server-rendered HTML as the control surface.

## GEO KPIs (replace traditional rank tracking)

| KPI | Definition | Benchmark |
|-----|------------|-----------|
| Mention Rate | % of AI answers in a tracked prompt set that name your brand | <5% invisible, 5–15% emerging, 15–30% strong, >30% category leader |
| Citation Rate | % of those answers that include a clickable link to your domain | Perplexity highest citation/mention ratio; Google AI Mode lowest |
| Share of Voice | Brand mentions vs each tracked competitor across the prompt set | Track per-prompt-cluster to detect topical weakness |

## Anti-patterns

- Treating GEO as a single-platform game (ChatGPT-only) — each engine has different source sets and retrieval mechanics.
- Blocking `OAI-SearchBot` / `Claude-SearchBot` / `PerplexityBot` while keeping `Googlebot` allowed — you remain visible on Google AIO but invisible on ChatGPT, Claude, Perplexity citations.
- Publishing schema that contradicts visible page content — AI engines verify and penalize mismatches.
- Optimizing only for citation count, ignoring Share of Voice — high mentions with low citation links yield low downstream traffic.
