# Intl API Patterns

Availability, caching, and output traps for locale-aware formatting. Constructor options are model-known; use the native `Intl` API before adding a formatting library.

## Availability

| API | Status |
|-----|--------|
| `DateTimeFormat`, `NumberFormat`, `RelativeTimeFormat`, `ListFormat`, `PluralRules`, `DisplayNames` | Use directly |
| `Segmenter` | Confirm against the project's browser support policy |
| `DurationFormat` | Baseline newly available since March 2025 ([web.dev](https://web.dev/blog/intl-durationformat-baseline)); feature-detect with `'DurationFormat' in Intl` and fall back to `h:mm:ss` for older browsers |

Browsers and Node bundle their own CLDR data. Refresh the base image of long-lived containers on the same cadence as `tzdata` (`icu-message-format.md` § Format Choice).

## Rules

- Pass the resolved locale to every call; never hardcode a locale literal or rely on the runtime default.
- Pass an explicit `timeZone` for dates rendered on the server, or the server and client output differ and hydration fails.
- Format currency from an amount and its currency code. The code comes from the transaction, not from the locale; let `Intl` choose the fraction digits (JPY 0, USD 2).
- Never parse, compare, or assert on formatted strings byte for byte. Separators, narrow no-break spaces, and currency signs (`¥` / `￥`) change between CLDR versions; assert with `formatToParts` or normalize whitespace.
- `RelativeTimeFormat`: choose the largest unit whose rounded value is at least 1, with `numeric: 'auto'` for "yesterday".
- Build list text with `ListFormat`, not `join(', ')`.
- Truncate user text by grapheme with `Segmenter`, so emoji and combining marks stay intact. Split Japanese, Chinese, and Thai words with `granularity: 'word'`, filtering on `isWordLike`.

## Performance

Constructing a formatter is expensive; `.format()` is not. Cache formatters in a `Map` keyed by locale + options, and create them outside render loops or in `useMemo`.
