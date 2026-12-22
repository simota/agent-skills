# JSON-LD Structured Data Templates

JSON-LD syntax for Product, BlogPosting, FAQPage, BreadcrumbList, Organization, LocalBusiness, and SoftwareApplication is model-known. Take required and recommended fields from the current Google documentation for the type. This file keeps the local rules and the composition pattern.

## Rules

- **FAQ rich results no longer appear in Google Search** (since 2026-05-07), and HowTo rich results were retired in 2023. `FAQPage` and `HowTo` remain valid Schema.org types. Add them to describe real page content, never as a rich-result tactic. [Source: https://searchengineland.com/google-to-no-longer-support-faq-rich-results-476957]
- **Google requires no schema for AI Overviews or AI Mode**; structured data serves rich-result eligibility and entity clarity. [Source: https://developers.google.com/search/docs/appearance/ai-features]
- **Use the most specific subtype**: `BlogPosting` over `Article`, `LocalBusiness` over `Organization`, `OnlineStore` over `LocalBusiness`.
- On key cite-target pages, combine `Article` + `ItemList` + `FAQPage` in one `@graph`, each only where the page shows that content.
- Every claim in the markup must be visible on the page. Never emit `aggregateRating`, `priceValidUntil`, or `hasCredential` values that the page does not show or that are expired.
- Escape `<` in serialized user data so that it cannot close the `<script>` element.
- On YMYL pages, fill `author` with `url`, `jobTitle`, and `hasCredential`.

## Composition Pattern

Nest related entities in one `@graph` and link them with `@id`.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://example.com/#org",
      "name": "Company Name",
      "url": "https://example.com/",
      "sameAs": ["https://github.com/company"]
    },
    {
      "@type": "BlogPosting",
      "@id": "https://example.com/post#article",
      "headline": "Article title",
      "datePublished": "2026-01-15T08:00:00+09:00",
      "dateModified": "2026-05-20T10:00:00+09:00",
      "author": {
        "@type": "Person",
        "name": "Author Name",
        "url": "https://example.com/author",
        "jobTitle": "Senior Engineer"
      },
      "publisher": { "@id": "https://example.com/#org" }
    }
  ]
}
</script>
```

Validate with the Google Rich Results Test for supported types and with the Schema.org validator for the rest.
