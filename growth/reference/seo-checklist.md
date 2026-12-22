# SEO Implementation Checklist

## Per-Page Requirements

- [ ] Unique `<title>` (50-60 chars, keyword first)
- [ ] Unique `<meta name="description">` (150-160 chars)
- [ ] Canonical URL: `<link rel="canonical" href="...">`
- [ ] Single H1 tag with primary keyword
- [ ] Heading hierarchy (H1 > H2 > H3, no skipping)
- [ ] Image alt text (descriptive, not stuffed)
- [ ] Internal links to related pages

## Technical SEO

- [ ] robots.txt configured
- [ ] XML sitemap submitted
- [ ] HTTPS everywhere
- [ ] Mobile responsive
- [ ] Core Web Vitals passing
- [ ] No duplicate content
- [ ] 301 redirects for moved pages

## AI Overview / AI Mode Optimization

- Put a direct answer (2–3 sentences) at the top of the page before any preamble; put evidence and nuance below it.
- Show author bios with credentials, publication dates, and update history.
- Link to primary sources and cite first-hand experience.
- Crawler policy, KPIs, and sources → `reference/geo-optimization.md`. Schema rules → `reference/json-ld-templates.md`.

### Semantic HTML + Entity Optimization

- Use `<article>`, `<section>`, `<aside>`, `<nav>` — avoid `<div>` for structural content
- Mention entities (people, places, concepts) consistently with their canonical names
- Build topic clusters: one pillar page + multiple supporting pages linked bidirectionally

## Framework Metadata

Use the installed framework's metadata API and inspect the generated HTML. For Next.js App Router:

- Set `metadataBase`, `title.template`, and default Open Graph values in the root layout; override per page.
- A page-level `openGraph` object replaces the layout's object; it does not deep-merge. Repeat the fields that the page needs.
- `generateMetadata` and `metadata` work only in Server Components, and `params` is a promise.
- A relative URL in `fetch` fails on the server; call the data layer directly.

Social card requirements → `reference/ogp-twitter-card-guide.md`.
