# I18N Library Setup Guide

Library selection, setup traps, and per-Recipe behavior. Installation and provider boilerplate is model-known: read the installed version's official docs before writing configuration.

## Library Selection

| Library | Framework | Best For |
|---------|-----------|----------|
| i18next + react-i18next | React | Large React apps, rich ecosystem, plugin extensibility |
| next-intl | Next.js App Router | RSC-native, locale routing, server-side translations without prop drilling |
| next-i18next v16 | Next.js (App + Pages) | Unified App/Pages Router support; `getT()` for Server Components, `useT()` for Client Components |
| react-intl (FormatJS) | React | ICU-heavy projects, MF2-ready via `@formatjs/intl` |
| vue-i18n v11 | Vue 3 | Vue Composition API (requires `@intlify/unplugin-vue-i18n` with `icu: true` for ICU parsing). v11 removed `tc`/`$tc` and deprecated the Legacy API and `v-t`, which v12 removes ([breaking changes](https://vue-i18n.intlify.dev/guide/migration/breaking11)) — Composition API only for new projects |
| LinguiJS v4.10+ | React (incl. RSC) | Lightweight, macro-based extraction, small bundle (~5 kB); RSC support via per-request cache |
| iOS String Catalogs (`.xcstrings`) | Swift / SwiftUI (Xcode 15+) | Default for new iOS 17+ projects; JSON-backed, supports CLDR plural categories natively, auto-extracted from `String(localized:)` / `LocalizedStringKey`; replaces legacy `Localizable.strings` + `.stringsdict` pairs |
| Android `strings.xml` + `plurals.xml` + `LocaleConfig` | Kotlin / Jetpack Compose | Resource-based localization with `stringResource()` / `pluralStringResource()`; `LocaleConfig` (`res/xml/locales_config.xml`) enables per-app language preferences in system Settings (Android 13+ / API 33+) |
| `xliff` / `xlf` exchange | iOS / Android cross-TMS | Standard interchange via `xcodebuild -exportLocalizations` (iOS) and Android Studio Translations Editor export; route into Lokalise / Crowdin / Phrase / Smartling |

### Decision Criteria

- **Already using a library?** Stay with it.
- **Next.js App Router?** next-intl, or i18next with a server instance per request.
- **Heavy ICU message usage?** react-intl (native ICU).
- **Vue project?** vue-i18n.
- **Unsure?** Default to i18next (largest ecosystem).

## Setup Contract

- Declare `supportedLngs` / `locales` and the fallback once, in one routing or settings module that server, client, and tests import.
- Split messages by namespace (`common`, `auth`, `errors`) and load them lazily.
- React already escapes output: set i18next `interpolation.escapeValue: false`, and never render a translated string as raw HTML.
- Resolve the locale on the server and pass it down. Detecting `navigator.language` in an effect causes a hydration flash; resolution order → `locale-negotiation.md`.
- Server Components: create the i18next instance per request, never as a module singleton shared between users.
- Type the message keys from the source-locale JSON (`icu-message-format.md` § Type-Safe Keys).

### Next.js Traps

- Next.js 16 renamed `middleware.ts` to `proxy.ts` (same behavior, Node.js runtime; the old name is deprecated). next-intl's `createMiddleware(routing)` is exported from that file unchanged. Source: [Next.js — Proxy](https://nextjs.org/docs/app/getting-started/proxy).
- `params` and `requestLocale` are Promises; `await` them.
- Call `setRequestLocale(locale)` in every statically rendered layout and page, and return all locales from `generateStaticParams`.
- Exclude `api`, `_next`, and files with an extension from the locale matcher.

## Per-Recipe Behavior Notes (SKILL.md excerpt)

- **extract** (default): SCAN → EXTRACT → VERIFY → PRESENT; hardcoded strings become `t()` calls with semantic nested keys; load `library-setup.md`.
- **intl**: Intl API integration for dates, currencies, numbers, relative time, durations, and segmentation; load `intl-api-patterns.md`.
- **keys**: Namespace design and key naming; load `icu-message-format.md`.
- **rtl**: CSS logical properties, bidi isolation, `dir` attribute wiring; load `rtl-support.md`.
- **pluralize**: CLDR plural-rule implementation, ICU `plural` / `selectordinal` branch authoring per locale (Arabic 6 / Polish 4 / English 2 / Japanese 1 forms), fallback strategy, and branch-coverage testing; load `pluralize-cldr-rules.md`. For source-language copy authoring use Prose; for framework-specific translation hooks (`t()` call sites, `<Plural>` components) use Artisan; for spec-level L10n requirements use Scribe[unified].
- **locale**: BCP 47 parsing and canonicalization, `Accept-Language` negotiation, fallback chain design (`zh-Hant-HK → zh-Hant → zh → default`), user-override persistence (cookie / user record), geolocation-inferred defaults vs explicit user choice; load `locale-negotiation.md`. For source-language copy use Prose; for framework middleware / RSC locale wiring use Artisan; for supported-locale SLA and spec requirements use Scribe[unified].
- **translate**: TMS integration (Lokalise / Crowdin / Phrase / Smartling), translation-memory reuse strategy, source-string change detection, translator briefing (description / max length / screenshots), QA gates (placeholder parity, HTML tag integrity, ICU syntax, coverage), and release workflow; load `translate-tms-workflow.md`. For source copy authoring use Prose; for extractor output format wiring use Artisan; for locale-coverage SLA use Scribe[unified].
- **mobile**: iOS / Android native i18n. iOS: extract Swift `String(localized:)` / `LocalizedStringKey` / `Text("...")` into `.xcstrings` (Xcode 15+ default for new iOS 17+ projects, supports CLDR plural categories natively); migrate legacy `Localizable.strings` + `.stringsdict` to a single String Catalog. Android: extract Kotlin / Compose `stringResource(R.string.*)` and `pluralStringResource()` into `res/values/strings.xml` + `res/values/plurals.xml` + `res/values/arrays.xml`; wire `LocaleConfig` (`res/xml/locales_config.xml`, Android 13+ / API 33+) for per-app language preferences in system Settings. Use xliff exchange (`xcodebuild -exportLocalizations` on iOS; Android Studio Translations Editor / `xliff-tools` on Android) to feed Lokalise / Crowdin / Phrase / Smartling. Return translated resources to `Native` for build integration via `NATIVE_TO_POLYGLOT_HANDOFF` / `POLYGLOT_TO_NATIVE_HANDOFF`. For React Native / Flutter / Kotlin Multiplatform / Compose Multiplatform: out of scope for this skill (per Native's contract); use the relevant cross-platform i18n library through `Builder` / `Artisan` instead.
