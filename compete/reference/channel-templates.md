# Channel Templates

Purpose: Platform-specific profile and content templates for engineer self-branding.
Read when: PROFILE or NARRATIVE mode, when the user needs optimized content for a specific channel.

Ranking weights, reach penalties, and platform features change without notice. Fetch the platform's own documentation before citing one.

## GitHub Profile README

```markdown
# Hi, I'm [Name]

[One-line positioning statement from Tech×Domain×Perspective]

## About Me
- Currently working on: [Current focus project/area]
- Currently learning: [Active learning area]
- Ask me about: [Your expertise topics — 3 max]
- I write at: [Blog/Qiita/Zenn URL]
- How to reach me: [Preferred contact]

## Tech Stack
[Primary technologies — limit to 8-10 core tools]

## Featured Work
| Project | Description | Tech |
|---------|-------------|------|
| [Repo 1] | [Impact-focused description] | [Stack] |

## Recent Articles
- [Title 1](URL) — [One-line summary]

## Stats
[GitHub stats card — optional, only if metrics are meaningful]
```

- Pin 4-6 repositories that demonstrate the niche (6 is the maximum).
- Each pinned repo's README frames problem → solution → result.
- GitHub Sponsors visibility is a stronger trust signal than star count.

## LinkedIn

### Headline Formula

```
[Role/Title] | [Tech×Domain niche] | [Key achievement or perspective]
```

Examples:
- "Backend Engineer | FinTech × Rust | 低レイテンシ決済システムの設計・構築"
- "SRE | クラウドインフラ × 可観測性 | 99.99% SLA達成の仕組みづくり"

Rules: max 220 characters; include primary tech-stack keywords for recruiter search; quantify when possible.

### About Section Template

```
[Hook — 1 sentence that captures attention]
[What you do — 2-3 sentences on your expertise and domain]
[Key achievements — 3-5 bullet points with quantified results]
[What drives you — 1-2 sentences on perspective/philosophy]
[Current focus — 1 sentence on what you're working on now]
[CTA — how to connect or collaborate]
```

### Featured and Experience

- Pin 3-5 Featured items (talks, articles, projects, media) and update quarterly.
- Lead each role with impact: "[Action verb] + [what] + [quantified result]".

### Platform Notes

- Creator Mode was removed in March 2024; its features are on by default. Do not instruct users to "enable Creator Mode."
- The profile hashtag ("Talks about") fields were removed in February 2024; topic classification uses the About section.
- Recommend a newsletter to engineers who want consistent long-form distribution.

## Technical Blog (Personal Domain)

Own the domain first, because the engineer keeps the SEO equity. Pick one framework per article:

| Type | Structure | Best For |
|------|-----------|----------|
| Deep Dive | Problem→Investigation→Solution→Lessons | Technical authority |
| Tutorial | Goal→Prerequisites→Steps→Result | SEO + helpfulness |
| Opinion | Thesis→Evidence→Counterargument→Conclusion | Thought leadership |
| Retrospective | Context→What happened→Analysis→Takeaways | Experience credibility |
| Comparison | Criteria→Tool A vs B→Recommendation | Search traffic |

## Qiita

- High-performing formats: beginner guides, cheat sheets, error resolution, technology reviews, hands-on "I tried X" articles.
- Advent Calendar in December is the annual exposure peak.
- Tags: 5 maximum. Combine specialty tags with popular tags.
- State version info and prerequisites; back opinions with code or official documentation.
- Organization articles also contribute to the employer's tech branding.

## Zenn

- Articles: deep technical explanations and implementation logs. Scraps: casual learning logs.
- Books: systematic series of 10+ chapters, free or paid (¥200-1,000 by depth and originality). Structure: why this topic → 7 progressively deeper chapters → comprehensive hands-on → next steps.
- Articles are managed as Markdown through GitHub integration; badges and paid books monetize.

## note

- Target non-engineer audiences (HR, executives, PMs) with career essays, management insights, and architecture-decision rationale told as a story.
- Move deep technical content and code blocks to Qiita/Zenn.

## X (Twitter)

- Bio: positioning statement + 3 specialty tags + link. Pin representative work, a thread, or a self-introduction.
- Threads: hook → 5-10 posts → CTA. For an article, summarize it in 3-5 posts and include the link.
- Use 1-2 niche-relevant hashtags at most.
- Allocate 70% of time to engagement, 30% to new posts.

## YouTube / Shorts / Reels

| Format | Length | Purpose |
|--------|--------|---------|
| "X in 100 Seconds" | 1-2 min | Rapid concept explainer |
| Code Report | 5-8 min | Tech news + opinion |
| Tutorial | 8-15 min | Step-by-step walkthrough |
| Shorts / Reels | 15-60 sec | Clips repurposed from long-form, coding timelapse |

- Split each long-form video into 3-5 Shorts.
- Thumbnails: 3-5 words, high contrast. The first 3 seconds of a short carry the hook.
- Authenticity beats high production.

## Conference CFP

```markdown
## Title
[Specific, curiosity-provoking title]

## Abstract (200-300 words)
[Paragraph 1: Problem statement — an issue the audience relates to]
[Paragraph 2: Approach — your unique solution]
[Paragraph 3: Audience takeaways — 3 concrete takeaways]

## Target Audience
[Level and prerequisite knowledge]

## Outline
1. [Intro (5 min)]
2-4. [Main content (10 min each)]
5. [Summary + Q&A (5 min)]

## Speaker Bio
[Positioning statement + experience/track record specific to this talk]
```

- Start with small local events to build a track record.
- Budget 40h of preparation for a 1h talk.
- After speaking: publish slides, write a blog post, share on social media.
- Read the target event's current CFP page for submission caps and session types.

## Newsletter

| Platform | Best For |
|----------|----------|
| Substack | Early personal brand; built-in discovery network |
| beehiiv | Growth phase; referral and ad network |
| Ghost | Self-hosted professional; custom domain and memberships |
| Resend + React Email | Creators wanting full code-level control |

Structure: hook (this week's theme in one sentence) → one deep insight or practical finding → 3-5 curated links with one-line commentary → CTA for replies or shares.
