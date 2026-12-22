# Multi-Platform Bio

Purpose: the canonical bio family, its length budgets, and the platform tuning rules. Bios must be **coherent** (same person everywhere) and **calibrated** (length, tone, reader).

## Scope Boundary

- IN scope: bio length budgets per platform, tone calibration, derivation chain (positioning → variants), social-proof placement, photo guidance, refresh cadence.
- OUT of scope: positioning statement / Topic DNA (`brand topic-dna`), portfolio site IA (`brand portfolio`), full LinkedIn or GitHub profile structure (`brand profile`), CFP authoring (`brand content`), microcopy / error strings (delegate to `prose`).

## One Canonical Source

All bios derive from one **Master Positioning Statement** (the output of `brand topic-dna`). Update the master, propagate to variants. Never hand-edit a single platform without updating master.

| Variant | Length | Where |
|---------|--------|-------|
| Master positioning | 1 sentence (15–25 words) | Internal canonical |
| GitHub one-line | 60–160 chars | github.com profile bio field |
| X / Twitter bio | ≤160 chars | x.com/username |
| Bluesky bio | ≤256 chars | bsky.app/profile |
| LinkedIn headline | ≤220 chars | role + DNA, search-discoverable |
| LinkedIn About | hook within 275 chars (mobile fold); 2,600 max | About section |
| Conference bio | 50 words | speaker page / program |
| Press bio | 100 words | journalists / interviews |
| Long bio | 200 words | personal site /about, podcast guest forms |

## Tone and Person

| Platform | Voice |
|----------|-------|
| GitHub | First person; engineer-peer; technical jargon OK |
| X | First person; sharper; sentence-fragment and humor OK |
| Bluesky | First person; warmer than X; technical-craft community |
| LinkedIn | First person; outcome-and-expertise framed; warmer than corporate-speak |
| Conference | Third person ("Sarah Chen is...") + 1 humanizing detail |
| Long bio | One person throughout: first on modern /about pages and podcast forms, third for award nominations |
| Press | Third person; one credentialing line + one currently-doing line |

## Social Proof Placement

| Proof | Where to put it |
|------|-----------------|
| Award / book / specific recognition | Master + long bio + LinkedIn About |
| Talks / OSS maintainership | Long bio + conference bio |
| Employer (if notable + current) | LinkedIn headline + long bio |
| Newsletter / podcast subscriber count | X / Bluesky bio + long bio |
| Specific outcome metric | Long bio only |

Front-load the strongest proof; do not put every proof in every bio.

## Photo

Same photo across platforms (2 at most: formal + casual), updated within the last 2 years, consistent color treatment, square crop for avatars. Alt text describes person + context, not "headshot".

## Phrases To Cut On Sight

"Passionate about ___" · "rockstar / ninja / wizard / guru" · "helping companies achieve ___" · "lifelong learner" · "award-winning" without naming the award · "solving complex problems" · "synergize / leverage / utilize" · "coffee enthusiast".

A humanizing detail is allowed once in the long or conference bio, never in short bios; it must be specific, true, and consistent with the professional brand.

## Refresh Cadence

| Trigger | Update |
|---------|-------------|
| Topic DNA evolved | All variants |
| Major recognition (book, award, talk) | Long + LinkedIn + conference |
| Job change | LinkedIn + long + master |
| Photo refresh | All photos |
| Quarterly drive-by | Stale role and recent-talk references |

## Workflow

1. Get master positioning from `brand topic-dna` output.
2. Derive the variants in the table order, contracting or expanding from the master.
3. Audit anti-phrases, truncation (payoff inside the visible length), and photo coherence.
4. Confirm the bio agrees with the portfolio's hire-readiness signal.
5. Set the refresh date and document master + variants in one canonical artifact.

## Output Template

```yaml
multi_platform_bio:
  master_positioning: "I help fintech teams keep Postgres fast and audit-clean at high scale."
  variants:
    github: { length_chars: 0, text: "" }
    x: { length_chars: 0, text: "", pinned_link: "" }
    bluesky: { length_chars: 0, text: "" }
    linkedin_headline: { length_chars: 0, text: "" }
    linkedin_about_fold: { length_chars: 0, text: "" }
    linkedin_about_full: { length_chars: 0, text: "" }
    conference: { word_count: 50, voice: third_person, text: "" }
    long: { word_count: 200, voice: first_person, text: "" }
    press: { word_count: 100, voice: third_person, text: "" }
  social_proof_distribution:
    awards: [long, linkedin_about_full]
    talks: [long, conference]
    employer: [linkedin_headline, long]
    newsletter_size: not_yet
  photo:
    primary: avatar_v3.jpg
    used_on: [github, x, bluesky, linkedin]
    age_months: 8
    alt_text: ""
  anti_phrase_audit: PASS
  refresh:
    last_updated: YYYY-MM-DD
    next_review: YYYY-MM-DD
  handoff:
    portfolio: about_page_long_bio
    github: profile_readme
    linkedin: profile_full_optimization
    conference: cfp_authoring_prep
```

## Deliverable Contract

A multi-platform bio package is complete when:

- Master positioning is one sentence ≤ 25 words and every variant derives from it.
- Length budgets are respected per platform (LinkedIn About first fold ≤ 275 chars, conference 50 words, long 200 words).
- Tone and person are calibrated per platform and consistent within it.
- Photo is coherent across platforms.
- Anti-phrase audit passes.
- Social proof is distributed per the placement table.
- Refresh cadence is set.
