# ICU Message Format & Translation Key Conventions

Format choice, message-authoring rules, and key conventions. ICU `plural` / `select` / `selectordinal` syntax is model-known; per-locale plural branches → `pluralize-cldr-rules.md`.

## Format Choice

| Format | Use it when |
|--------|-------------|
| **ICU MessageFormat 1** | Existing MF1 codebases, and any project whose strings pass through a TMS or library without confirmed MF2 support |
| **MessageFormat 2** (stable since CLDR 47, March 2025) | New projects where the library, the extractor, and the TMS all round-trip MF2; confirm each one before choosing |

- Do not migrate an MF1 codebase to MF2 unless every TMS boundary is confirmed.
- Refresh CLDR / ICU on the same cadence as tzdata. CLDR 49 (October 2026) is the latest release located ([release note](https://cldr.unicode.org/downloads/cldr-49)); a long-lived container on an older ICU disagrees with newer browsers on plural categories and number formats. Check a Node runtime with `process.versions.cldr`.

## Message Authoring Rules

- Keep the whole sentence inside each plural/select branch; never concatenate translated fragments.
- `select` always has an `other` branch; use it for unknown gender or type values.
- Use `=0` only when zero has its own UX text.
- Interpolation syntax follows the library: ICU uses `{name}`, i18next's native format uses `{{name}}`. Do not mix them in one file.

## Translation Key Conventions

Use nested keys organized by feature or page, never flat camelCase (`home.hero.title`, not `homeHeroTitle`).

### Namespace Design

```
locales/<locale>/
├── common.json      # Shared buttons, labels, status, pagination
├── auth.json        # Login, signup, password reset
├── <feature>.json   # One file per feature
├── errors.json      # Error messages
└── validation.json  # Form validation messages
```

### Key Naming Patterns

| Pattern | Example | Use Case |
|---------|---------|----------|
| `feature.element.action` | `auth.login.submit` | Button actions |
| `feature.element.state` | `order.status.pending` | Status text |
| `feature.message.type` | `cart.error.empty` | Error/success messages |
| `feature.label.field` | `profile.label.email` | Form labels |
| `feature.placeholder.field` | `search.placeholder.query` | Input placeholders |
| `feature.title.page` | `settings.title.page` | Page titles |

### Translator Comments

```json
{
  "greeting": "Hello, {{name}}!",
  "_greeting_comment": "Appears at the top of the dashboard. 'name' is the user's first name.",

  "items_count": "{count, plural, one {# item} other {# items}}",
  "_items_count_comment": "Shopping cart item count. Keep it short for mobile.",

  "delete_confirm": "Are you sure you want to delete \"{{itemName}}\"?",
  "_delete_confirm_comment": "Confirmation dialog. itemName can be long (up to 50 chars)."
}
```

## Type-Safe Keys

Derive key types from the source-locale JSON so an unknown key fails the type check:

- next-intl: `declare module 'next-intl' { interface AppConfig { Messages: typeof en; Locale: ... } }`
- i18next: `declare module 'i18next' { interface CustomTypeOptions { defaultNS: 'common'; resources: { common: typeof common } } }`

## AI Translation Workflow

Machine translate → human review → update translation memory. Open the generated strings as a pull request, never commit them to the default branch directly, and pass the `_comment` fields and glossary to the model as context. TMS integration and QA gates → `translate-tms-workflow.md`.
